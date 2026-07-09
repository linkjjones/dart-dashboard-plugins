-- DART Dashboard initial schema

-- Current work tickets
CREATE TABLE tickets (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  help_ticket TEXT,
  bips_ticket TEXT,
  summary TEXT NOT NULL,
  priority_score INTEGER,
  action_tier INTEGER,
  action_description TEXT,
  customer_case TEXT,
  customer_name TEXT,
  days_since_comment INTEGER,
  last_commenter TEXT,
  qa_result TEXT,
  qa_tester TEXT,
  qa_date TEXT,
  pr_urls TEXT,  -- JSON array serialized as text
  created_at TEXT DEFAULT (datetime('now')),
  updated_at TEXT DEFAULT (datetime('now'))
);

-- Tested fixes needing action
CREATE TABLE tested_fixes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  bips_ticket TEXT,
  help_ticket TEXT,
  summary TEXT NOT NULL,
  qa_date TEXT,
  qa_tester TEXT,
  qa_result TEXT,
  customer_version TEXT,
  priority_score INTEGER,
  hotfix_pr_url TEXT,
  hotfix_pr_state TEXT,
  pr_to_main_status TEXT,
  pr_to_main_url TEXT,
  next_action TEXT,
  created_at TEXT DEFAULT (datetime('now')),
  updated_at TEXT DEFAULT (datetime('now'))
);

-- PR queue
CREATE TABLE pr_queue (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  pr_number INTEGER NOT NULL,
  title TEXT NOT NULL,
  url TEXT NOT NULL,
  author TEXT,
  base_branch TEXT,
  ready_at TEXT,
  approval_count INTEGER,
  repo TEXT,
  created_at TEXT DEFAULT (datetime('now')),
  updated_at TEXT DEFAULT (datetime('now'))
);

-- Meeting briefing talking points
CREATE TABLE talking_points (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  jira_key TEXT,
  customer_name TEXT,
  item_type TEXT,  -- 'ticket' or 'other'
  status TEXT,
  action_taken TEXT,
  last_activity_ts TEXT,
  created_at TEXT DEFAULT (datetime('now'))
);

-- Sync status tracking
CREATE TABLE sync_status (
  id INTEGER PRIMARY KEY CHECK (id = 1),  -- singleton row
  status TEXT,
  started_at TEXT,
  completed_at TEXT,
  ticket_count INTEGER,
  message TEXT
);

-- Indexes for common queries
CREATE INDEX idx_tickets_tier ON tickets(action_tier);
CREATE INDEX idx_tickets_priority ON tickets(priority_score);
CREATE INDEX idx_tickets_help ON tickets(help_ticket);
CREATE INDEX idx_pr_queue_author ON pr_queue(author);
CREATE INDEX idx_tested_fixes_bips ON tested_fixes(bips_ticket);
