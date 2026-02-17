# Feature Specification: Bronze Tier Personal AI Employee - Vault Watcher System

**Feature Branch**: `001-vault-watcher-system`
**Created**: 2026-02-14
**Status**: Draft
**Input**: Build Bronze tier Personal AI Employee system that processes action items discovered by watchers (Gmail or filesystem) and creates actionable plans using Claude Code. The system operates entirely within an Obsidian vault using local Markdown files.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Watcher Detects New Items (Priority: P1)

As a user, I want the system to automatically monitor an external source (Gmail inbox or filesystem directory) and create action item files in my Obsidian vault whenever new items are detected, so I don't have to manually track incoming work.

**Why this priority**: This is the foundational capability. Without a working watcher, there are no action items to process. This is the first integration point between external data sources and the vault.

**Independent Test**: The watcher can be fully tested standalone by: (1) Creating a new email/file in the monitored source, (2) Waiting for the watcher to run, (3) Verifying an action item .md file appears in `/Needs_Action/` with correct content structure. This delivers value immediately: users can see new work items without manual checking.

**Acceptance Scenarios**:

1. **Given** the watcher is running and monitoring Gmail, **When** a new email arrives in the inbox, **Then** an action item file is created in `/Needs_Action/` with: email subject as title, sender info, timestamp, and preview text
2. **Given** an action item was already created, **When** the same email is seen again, **Then** no duplicate is created (duplicate detection works)
3. **Given** the watcher is monitoring a filesystem directory, **When** a new .txt or .md file appears, **Then** an action item file is created in `/Needs_Action/` with filename, size, creation time

---

### User Story 2 - Claude Code Processes Action Items (Priority: P2)

As a user, I want Claude Code to automatically read action items from `/Needs_Action/`, analyze them against my business rules (from `Company_Handbook.md`), create structured plans in `/Plans/`, and move processed items to `/Done/`, so my work is automatically organized and ready to execute.

**Why this priority**: P2 because it depends on P1 (watcher must create items first). This is the core reasoning/planning capability that transforms raw items into actionable plans.

**Independent Test**: Can be tested by: (1) Manually creating a test action item in `/Needs_Action/`, (2) Running the Claude Code process, (3) Verifying a `Plan_[timestamp].md` file appears in `/Plans/` with structured sections and checkboxes, and the original item is moved to `/Done/`. This delivers value: action items become executable plans.

**Acceptance Scenarios**:

1. **Given** an action item file in `/Needs_Action/`, **When** Claude Code processes it, **Then** a plan file is created with: title, summary, step-by-step tasks (as checkboxes), resource requirements, priority level, estimated time to complete
2. **Given** a plan is created, **When** all checkboxes are marked complete, **Then** the plan is automatically moved to `/Done/`
3. **Given** an action item contains references to contacts or resources, **When** Claude Code processes it, **Then** it enriches the plan with relevant information from vault (e.g., contact details from `/Plans/Contacts.md` if it exists)

---

### User Story 3 - Dashboard Shows System Status (Priority: P3)

As a user, I want a real-time dashboard (`Dashboard.md`) that shows pending items, completed items, recent activity, and system health, so I can see at a glance what's happening in my AI employee system.

**Why this priority**: P3 because it's visibility only; the core functionality works without it. It makes the system usable and transparent but isn't required for Bronze tier MVP.

**Independent Test**: Can be tested by: (1) Checking that `Dashboard.md` exists and displays metrics, (2) Performing actions (creating items, processing plans), (3) Verifying dashboard updates reflect those changes within a reasonable time. This delivers value: users can monitor system activity.

**Acceptance Scenarios**:

1. **Given** the dashboard is open, **When** a new action item is created, **Then** the pending item count increases within 60 seconds
2. **Given** the dashboard is displayed, **Then** it shows: pending item count, completed item count, last activity timestamp, current folder structure status
3. **Given** a watcher encounters an error, **When** the dashboard is checked, **Then** the error is logged and visible in a "Alerts" section

---

### User Story 4 - Vault Setup and Configuration (Priority: P4)

As a developer, I want the system to validate and initialize the Obsidian vault with the required folder structure (`/Inbox`, `/Needs_Action`, `/Done`, `/Plans`, `/Logs`, `/Pending_Approval`, `/Approved`, `/Rejected`) and essential files (`Dashboard.md`, `Company_Handbook.md`), so the system has a consistent, known starting state.

**Why this priority**: P4 because it's a prerequisite for development/testing, but doesn't deliver end-user value directly. Required for all other stories to work but tested before deployment.

**Independent Test**: Can be tested by: (1) Pointing the system at a fresh vault path, (2) Running the initialization command, (3) Verifying all required folders exist and `Dashboard.md`/`Company_Handbook.md` are created with valid structure. This delivers value: ensures system reliability and consistency.

**Acceptance Scenarios**:

1. **Given** a fresh, empty Obsidian vault, **When** initialization runs, **Then** all required folders are created (do not throw error if they already exist)
2. **Given** initialization completes, **Then** `Dashboard.md` is created with template showing 0 pending items, 0 completed items, and current timestamp
3. **Given** initialization completes, **Then** `Company_Handbook.md` is created with placeholders for business rules and auto-approval thresholds (user can edit)

---

### Edge Cases

- What happens when the watcher encounters a network timeout while fetching Gmail? → Log error to `/Logs/`, queue retry for next run, don't crash
- How does the system handle action items with missing or malformed data? → Create plan anyway with available data, log warning to `/Logs/`
- What if the vault is synced with Obsidian Cloud while an item is being processed? → Ensure file operations use atomic writes; if collision detected, log to `/Logs/` and skip item
- What if `/Needs_Action/` contains hundreds of items? → Process in batches (e.g., 10 items per run); queue remaining items for next run
- What if a duplicate action item is detected but already partially processed? → Check `/Done/` and `/Plans/` before creating new item; skip if match found

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Watcher MUST monitor external source (Gmail or filesystem) and detect new items without user intervention
- **FR-002**: Watcher MUST create action item files in `/Needs_Action/` with format: `[source]_[timestamp]_[id].md` containing: title, source, timestamp, preview/content, processed flag
- **FR-003**: Watcher MUST prevent duplicate action items by tracking processed IDs in `/Logs/processed-ids.json` per watcher instance
- **FR-004**: Claude Code MUST read all action items from `/Needs_Action/` and parse their structure
- **FR-005**: Claude Code MUST analyze action items against rules in `Company_Handbook.md` (e.g., priority levels, auto-approval thresholds)
- **FR-006**: Claude Code MUST create plan files in `/Plans/` with: title, summary, numbered steps (as checkboxes), resource requirements, priority, estimated time
- **FR-007**: Claude Code MUST move processed action items from `/Needs_Action/` to `/Done/` after plan creation (retaining original file)
- **FR-008**: Claude Code MUST update `Dashboard.md` with: pending item count, completed item count, last activity timestamp, recent actions (last 24h)
- **FR-009**: System MUST log all actions to `/Logs/YYYY-MM-DD.json` in format: `{timestamp, action_type, source, target, status, error_message}`
- **FR-010**: System MUST handle common errors gracefully: network timeouts, missing files, malformed JSON/YAML; log to `/Logs/` and continue operation
- **FR-011**: System initialization MUST validate and create required vault structure: `/Inbox`, `/Needs_Action`, `/Done`, `/Plans`, `/Logs`, `/Pending_Approval`, `/Approved`, `/Rejected`
- **FR-012**: System initialization MUST create `Dashboard.md` and `Company_Handbook.md` with valid templates if not present
- **FR-013**: All credentials (Gmail API key, etc.) MUST be stored in environment variables (`.env` file, gitignored) and never in vault files
- **FR-014**: Process-action-items Agent Skill MUST encapsulate the analysis and plan creation logic (not hardcoded in scripts)

### Key Entities

- **Action Item**: A work item detected by a watcher; stored as Markdown file in `/Needs_Action/`; attributes: source, title, content preview, timestamp, unique ID, processed flag
- **Plan**: An analyzed action item transformed into a structured work plan; stored as Markdown file in `/Plans/`; attributes: title, summary, steps (with checkboxes), priority, estimated time, created timestamp
- **Watcher**: A process that monitors an external source (Gmail/filesystem) and creates action item files; attributes: source type, last run time, processed IDs, error log
- **Dashboard**: A live view file (`Dashboard.md`) showing system metrics and recent activity
- **Vault**: The Obsidian folder structure serving as the single source of truth for all data

### Non-Functional Requirements

- **Performance**: Watcher polls external source at least every 5 minutes (configurable); plans are created within 30 seconds of action item creation
- **Reliability**: Duplicate detection prevents processing the same item twice; transient errors trigger exponential backoff retry (max 3 attempts)
- **Maintainability**: All AI functionality encapsulated in Agent Skills; watcher code follows `BaseWatcher` pattern for consistency
- **Security**: No credentials in vault or code; `.env` file gitignored; audit logging of all operations in `/Logs/`

## Success Criteria *(mandatory)*

- **SC-001**: Watcher successfully detects and creates action items in `/Needs_Action/` within 5 minutes of external source change (verified by: action item file exists with correct timestamp and content)
- **SC-002**: Claude Code can read from and write to vault files without errors (verified by: plan files created in `/Plans/` with correct content and no I/O errors in logs)
- **SC-003**: Plans are created with clear, actionable checkboxes (verified by: plan file contains at least 3 numbered steps formatted as `- [ ] Step description`)
- **SC-004**: Dashboard reflects current system state (verified by: dashboard shows accurate pending/completed counts and updates within 60 seconds of user action)
- **SC-005**: System handles common errors gracefully without crashing (verified by: network timeout or missing file doesn't halt process; error logged to `/Logs/`)
- **SC-006**: Duplicate detection works correctly (verified by: same item processed twice creates only one plan; second attempt skipped with log entry)
- **SC-007**: Vault initialization creates all required folders and files on first run (verified by: all 8 folders exist and `Dashboard.md`/`Company_Handbook.md` are valid Markdown files)
- **SC-008**: System can process at least 10 action items per run without performance degradation (verified by: 10 items processed in < 2 minutes)

## Assumptions

1. **Vault Location**: Obsidian vault is at a configured path (e.g., environment variable `OBSIDIAN_VAULT_PATH`); no creation of vault itself is required (user sets up Obsidian separately)
2. **Gmail Access**: For Gmail watcher: API credentials provided via `GMAIL_API_KEY` env var; requires OAuth2 flow (manual user consent, token stored in env var)
3. **Read-Only Operations**: Bronze tier scope is read-only; no actual emails sent, no payments executed, no external API writes; all actions create files in vault only
4. **Manual Testing**: Bronze tier does not require automated test suite; manual testing and verification is acceptable (automated tests recommended for future tier)
5. **Single Watcher**: Only one watcher runs per deployment (either Gmail OR filesystem, not both); can be changed by deploying different watcher implementation
6. **No Process Manager**: PM2/supervisord not required for Bronze tier; manual script execution or cron job is sufficient; auto-restart is nice-to-have, not required

## Out of Scope

- External API writes (sending emails, making payments, posting to social media)
- Multi-user support or access control
- Real-time synchronization with Obsidian Cloud
- Integration with other tools (Slack, Jira, etc.)
- Advanced analytics or reporting beyond the Dashboard
- Web UI or mobile app (Obsidian vault UI only)
- Automated unit/integration test suite (manual testing sufficient for Bronze)

## Constraints

- All data MUST remain local in Obsidian vault (never uploaded to external services)
- Watcher frequency: maximum every 5 minutes (to avoid rate limiting); minimum every 60 seconds (reasonable user experience)
- Plan creation latency: maximum 30 seconds from item detection (reasonable Claude Code inference time)
- Vault storage: maximum 1GB assumed for Bronze tier (no archival or cleanup required yet)
- No external dependencies on MCP servers or complex infrastructure; local file I/O only

---

## Specification Quality Checklist

**Status**: Ready for validation

See `checklists/requirements.md` for detailed quality validation results.
