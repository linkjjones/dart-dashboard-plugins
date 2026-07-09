# DART Dashboard Plugins

DART-specific plugins for EETA (Escalations Engineering Troubleshooting Agent).

## Plugins

### DART Dashboard

Comprehensive ticket and PR tracking dashboard with multiple view modes.

**Features:**
- Multiple view modes: Kanban (tier-based), Table, Card list
- Ticket detail view with NOTES.md preview
- Tested fixes tracker (QA-passed fixes needing action)
- PR queue monitor (team PRs awaiting approval)
- Meeting briefing generator (standup talking points)
- Filtering and search (tier, priority, stale tickets, keyword)
- Data sync from Jira and GitHub
- SQLite-backed for fast queries

**Status:** 🟠 BETA

## Installation

### For DART Team Members

1. Open EETA
2. Navigate to **Knowledge → Marketplaces → Add marketplace**
3. Enter repository: `BT-Eng-Sandbox/dart-dashboard-plugins`
4. Select branch: `main` (or specific feature branch)
5. Enable "DART Dashboard" plugin
6. Check sidebar for the new tab

### First-Time Setup

After enabling the plugin:
1. Click the DART Dashboard tab in the sidebar
2. Click **Refresh** to sync initial data from Jira and GitHub
3. Data will populate (may take 30-60 seconds for first sync)

## Usage

### View Modes

**Kanban** - Tier-based board with columns for Action Required, Waiting, Done, Reference  
**Table** - Sortable table view with inline editing  
**Cards** - Large cards with full ticket details  

Switch views using the header buttons.

### Data Sync

- **Manual**: Click the refresh button in the header
- **Automatic**: Data syncs every 3 minutes (if enabled)
- **Claude skills**: Background sync during analyze runs

### Filters

Filter tickets by:
- Tier (1-4)
- Priority (high/medium/low)
- Staleness (>7 days since last comment)
- Keyword search (ticket ID, summary, customer)

## Development

### Adding New Plugins

This marketplace is for DART team plugins. To add a new plugin:

1. Create plugin folder: `plugins/my-plugin/`
2. Add manifests: `.claude-plugin/plugin.json`, `ui-plugin.json`
3. Create entry point: `screens/main.py` with `build()` function
4. Update marketplace manifest: `.claude-plugin/marketplace.json`
5. Push and test

See [EETA's AUTHORING-PLUGINS.md](https://github.com/BT-Eng-Sandbox/eeta/blob/main/AUTHORING-PLUGINS.md) for detailed guide.

### Database Schema

All plugins share the marketplace SQLite database. See `migrations/001_initial.sql` for schema.

Tables:
- `tickets` - Current work tickets
- `tested_fixes` - QA-passed fixes needing action
- `pr_queue` - Team PRs awaiting approval
- `talking_points` - Meeting briefing items
- `sync_status` - Sync timestamp tracking

### Contributing

1. Branch from `main`: `feat/your-feature` or `fix/issue-description`
2. Make changes and test locally
3. Push and create PR to `main`
4. Assign to DART team for review

## Troubleshooting

**Plugin doesn't appear**
- Verify marketplace was added correctly
- Check that plugin is enabled in Knowledge → Marketplaces

**No data showing**
- Click refresh button to trigger initial sync
- Check Jira/GitHub credentials are configured in EETA

**Database errors**
- SQLite migrations should run automatically on first launch
- Check EETA logs for migration failures

**UI doesn't render**
- Check for Python import errors in EETA logs
- Verify Flet components are compatible with EETA version

## Support

- EETA issues: [eeta/issues](https://github.com/BT-Eng-Sandbox/eeta/issues)
- Plugin issues: [dart-dashboard-plugins/issues](https://github.com/BT-Eng-Sandbox/dart-dashboard-plugins/issues)
- Internal: Ask in #escalations-engineering Slack

---

**Version**: 0.1.0 (BETA)  
**Last Updated**: 2026-07-09
