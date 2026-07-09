"""DART Dashboard plugin - entry point.

Orchestrates multiple views: kanban, table, cards, detail, tested fixes, PR queue, meeting briefing.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import flet as ft


def build(services: Any, state: Any, on_state_change: Callable[[], None], plugin_cfg: dict) -> ft.Control:
    """Plugin entry point.

    Args:
        services: EETA services (acli, gh, git, plugin_db, etc.)
        state: Global app state
        on_state_change: Callback to trigger re-render
        plugin_cfg: Plugin configuration (includes marketplace_alias)

    Returns:
        Flet Control to render in the sidebar tab
    """

    # View state held in closure
    current_view = {"name": "kanban", "selected_ticket": None}
    holder = ft.Container(expand=True)

    # Get database connection
    try:
        conn = services.plugin_db(plugin_cfg["marketplace_alias"])
    except Exception as e:
        return _error_view(f"Failed to connect to database: {e}")

    def show_kanban():
        """Switch to kanban view."""
        current_view["name"] = "kanban"
        current_view["selected_ticket"] = None
        holder.content = _build_kanban_view(conn, services, on_detail_click=show_detail)
        try:
            holder.update()
        except Exception:
            pass  # First render, not mounted yet

    def show_table():
        """Switch to table view."""
        current_view["name"] = "table"
        holder.content = _build_table_view(conn, on_detail_click=show_detail)
        try:
            holder.update()
        except Exception:
            pass

    def show_cards():
        """Switch to card list view."""
        current_view["name"] = "cards"
        holder.content = _build_cards_view(conn, on_detail_click=show_detail)
        try:
            holder.update()
        except Exception:
            pass

    def show_detail(ticket_id: str):
        """Switch to detail view for a specific ticket."""
        current_view["name"] = "detail"
        current_view["selected_ticket"] = ticket_id
        holder.content = _build_detail_view(conn, ticket_id, on_back=show_kanban)
        try:
            holder.update()
        except Exception:
            pass

    # Build the full dashboard with header
    header = _build_header(
        current_view=current_view,
        on_view_change=lambda view: {
            "kanban": show_kanban,
            "table": show_table,
            "cards": show_cards,
        }[view](),
        on_refresh=lambda: on_state_change(),
    )

    # Initial view
    show_kanban()

    return ft.Column([
        header,
        ft.Divider(height=1, thickness=1),
        holder,
    ], spacing=0, expand=True)


def _build_header(current_view: dict, on_view_change: Callable, on_refresh: Callable) -> ft.Control:
    """Build dashboard header with view toggles and actions."""

    def make_view_button(name: str, icon: str, label: str):
        is_active = current_view["name"] == name
        return ft.FilledButton(
            content=ft.Row([
                ft.Icon(icon, size=16),
                ft.Text(label, size=13),
            ], spacing=4, tight=True),
            on_click=lambda _e: on_view_change(name),
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.PRIMARY if is_active else ft.Colors.SURFACE_VARIANT,
                color=ft.Colors.ON_PRIMARY if is_active else ft.Colors.ON_SURFACE_VARIANT,
            ),
        )

    return ft.Container(
        content=ft.Row([
            ft.Text("DART Dashboard", size=20, weight=ft.FontWeight.W_600),
            ft.Container(expand=True),
            make_view_button("kanban", ft.Icons.VIEW_KANBAN, "Kanban"),
            make_view_button("table", ft.Icons.TABLE_CHART, "Table"),
            make_view_button("cards", ft.Icons.VIEW_AGENDA, "Cards"),
            ft.IconButton(
                icon=ft.Icons.REFRESH,
                tooltip="Refresh data",
                on_click=lambda _e: on_refresh(),
            ),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        padding=16,
    )


def _build_kanban_view(conn, services, on_detail_click: Callable) -> ft.Control:
    """Build kanban board view (tier-based columns)."""

    # Fetch tickets from database
    try:
        tickets = conn.execute("SELECT * FROM tickets ORDER BY priority_score DESC").fetchall()
    except Exception as e:
        return _error_view(f"Database error: {e}")

    # Group by tier
    by_tier = {1: [], 2: [], 3: [], 4: []}
    for t in tickets:
        tier = t[5]  # action_tier column
        if tier in by_tier:
            by_tier[tier].append(t)

    if not tickets:
        return _empty_state_view(
            icon=ft.Icons.ASSIGNMENT,
            title="No tickets yet",
            message="Tickets will appear here after syncing from Jira.",
        )

    def make_tier_column(tier: int, title: str, color: str):
        cards = [_make_ticket_card(t, on_detail_click) for t in by_tier[tier]]

        return ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Text(title, size=14, weight=ft.FontWeight.W_600),
                    ft.Container(
                        content=ft.Text(
                            str(len(by_tier[tier])),
                            size=11,
                            color=ft.Colors.ON_PRIMARY,
                        ),
                        bgcolor=color,
                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                        border_radius=999,
                    ),
                ], spacing=8),
                ft.Divider(height=1),
                ft.ListView(
                    controls=cards if cards else [
                        ft.Text("No tickets", size=12, italic=True, opacity=0.5)
                    ],
                    spacing=8,
                    expand=True,
                ),
            ], spacing=8),
            width=280,
            padding=12,
            border=ft.border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=8,
            expand=True,
        )

    return ft.Container(
        content=ft.Row([
            make_tier_column(1, "🔴 Action Required", ft.Colors.RED),
            make_tier_column(2, "⏳ Waiting", ft.Colors.AMBER),
            make_tier_column(3, "✅ Done", ft.Colors.GREEN),
            make_tier_column(4, "📁 Reference", ft.Colors.BLUE_GREY),
        ], spacing=12, expand=True, scroll=ft.ScrollMode.AUTO),
        padding=16,
        expand=True,
    )


def _make_ticket_card(ticket: Any, on_click: Callable) -> ft.Control:
    """Render a single ticket card."""
    help_ticket = ticket[1]  # help_ticket column
    summary = ticket[3]  # summary column
    priority = ticket[4]  # priority_score column

    return ft.Container(
        content=ft.Column([
            ft.Text(
                help_ticket or "N/A",
                weight=ft.FontWeight.W_700,
                color=ft.Colors.PRIMARY,
                size=12,
            ),
            ft.Text(
                summary or "No summary",
                size=12,
                max_lines=3,
                overflow=ft.TextOverflow.ELLIPSIS,
            ),
            ft.Text(
                f"Priority: {priority or 0}",
                size=10,
                opacity=0.6,
            ),
        ], spacing=4, tight=True),
        padding=10,
        bgcolor=ft.Colors.SURFACE_VARIANT,
        border_radius=6,
        on_click=lambda _e: on_click(help_ticket),
        ink=True,
    )


def _build_table_view(conn, on_detail_click: Callable) -> ft.Control:
    """Build table view (placeholder for now)."""
    return _empty_state_view(
        icon=ft.Icons.TABLE_CHART,
        title="Table view",
        message="Table view coming soon. Switch to Kanban to see tickets.",
    )


def _build_cards_view(conn, on_detail_click: Callable) -> ft.Control:
    """Build card list view (placeholder for now)."""
    return _empty_state_view(
        icon=ft.Icons.VIEW_AGENDA,
        title="Card list view",
        message="Card list view coming soon. Switch to Kanban to see tickets.",
    )


def _build_detail_view(conn, ticket_id: str, on_back: Callable) -> ft.Control:
    """Build ticket detail view (placeholder for now)."""
    return ft.Container(
        content=ft.Column([
            ft.Row([
                ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=lambda _e: on_back()),
                ft.Text(f"Ticket: {ticket_id}", size=18, weight=ft.FontWeight.W_600),
            ]),
            ft.Divider(),
            ft.Text("Detail view coming soon.", size=14, opacity=0.7),
        ], spacing=8),
        padding=16,
        expand=True,
    )


def _empty_state_view(icon: str, title: str, message: str) -> ft.Control:
    """Render an empty state with icon and message."""
    return ft.Container(
        content=ft.Column([
            ft.Icon(icon, size=64, opacity=0.3),
            ft.Text(
                title,
                size=18,
                weight=ft.FontWeight.W_600,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Text(
                message,
                size=13,
                opacity=0.7,
                text_align=ft.TextAlign.CENTER,
            ),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=12),
        alignment=ft.Alignment.CENTER,
        expand=True,
        padding=32,
    )


def _error_view(message: str) -> ft.Control:
    """Render an error view."""
    return ft.Container(
        content=ft.Column([
            ft.Icon(ft.Icons.ERROR_OUTLINE, size=64, color=ft.Colors.ERROR),
            ft.Text(
                "Error",
                size=18,
                weight=ft.FontWeight.W_600,
                color=ft.Colors.ERROR,
            ),
            ft.Text(
                message,
                size=13,
                text_align=ft.TextAlign.CENTER,
            ),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=12),
        alignment=ft.Alignment.CENTER,
        expand=True,
        padding=32,
    )
