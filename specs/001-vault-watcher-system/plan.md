# Implementation Plan: Bronze Tier Personal AI Employee - Vault Watcher System

**Branch**: `001-vault-watcher-system` | **Date**: 2026-02-14 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-vault-watcher-system/spec.md`; user building with Python 3.13+, Obsidian vault, BaseWatcher pattern, Agent Skills, environment variables, Bronze tier scope (read-only, no external actions).

## Summary

Build a Bronze tier Personal AI Employee system that automatically detects action items from external sources (Gmail or filesystem) using Python watchers, creates structured execution plans via Claude Code Agent Skills, and displays system status in an Obsidian Dashboard.md. All data remains local in the vault; operations are read-only. Focus: vault initialization, one working watcher (Gmail OR filesystem), plan generation, and dashboard updates.

## Technical Context

**Language/Version**: Python 3.13+

**Primary Dependencies**:
- `watchdog>=4.0.0` (filesystem monitoring)
- `google-api-python-client>=2.100.0` (Gmail API)
- `google-auth-oauthlib>=1.0.0` (OAuth 2.0 flow)
- `python-dotenv>=1.0.0` (environment variable management)
- `pyyaml>=6.0.0` (YAML parsing for vault files)

**Storage**: Local Markdown files in Obsidian vault (`/Needs_Action/`, `/Plans/`, `/Done/`, `/Logs/`)

**Testing**: Manual testing acceptable for Bronze tier; pytest optional for future tiers

**Target Platform**: Local machine (laptop/desktop) with Obsidian v1.10.6+ installed

**Project Type**: Single CLI-based Python application (no web/mobile)

**Performance Goals**:
- Watcher detection: < 5 minutes from external source change
- Plan generation: < 30 seconds from action item detection
- Dashboard update: < 60 seconds from action completion

**Constraints**:
- All data stored locally; no cloud uploads
- Watcher polling: 1-5 minutes (configurable)
- Read-only vault operations (no external API writes)
- Single watcher per deployment (Gmail OR filesystem, not both)
- No process manager required (Bronze tier)

**Scale/Scope**:
- Supporting 10+ action items per batch
- Vault up to 1GB
- Single user
- Bronze tier deliverables only

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principles Validation

| Principle | Status | Justification |
|-----------|--------|---------------|
| I. Local-First Architecture | ✅ PASS | All data in vault; external APIs read-only; no uploads |
| II. Human-in-the-Loop (HITL) | ✅ PASS | Bronze tier read-only scope; no sensitive actions; future approvals in `/Pending_Approval/` |
| III. Agent Skills Implementation | ✅ PASS | `process-action-items` skill at `.claude/skills/process-action-items/` encapsulates Claude Code logic |
| IV. Security and Privacy by Design | ✅ PASS | Credentials in `.env` (gitignored); audit logging to `/Logs/YYYY-MM-DD.json`; `DRY_RUN` mode supported |
| V. Autonomous Operation | ✅ PASS | Watcher runs as daemon/cron; exponential backoff for transient errors (1s, 2s, 4s); logging to `/Logs/` |
| VI. Test-First Development | ✅ PASS | Manual testing acceptable for Bronze; critical paths (vault I/O, dedup) documented for testing |
| VII. Observability and Monitoring | ✅ PASS | Dashboard.md auto-updates; structured JSON logging to `/Logs/YYYY-MM-DD.json` |
| VIII. Modular Watcher Architecture | ✅ PASS | `BaseWatcher` abstract class enforced; `FilesystemWatcher` and `GmailWatcher` inherit pattern |

**Gates**: ✅ ALL PASS - Ready for Phase 0 research.

## Project Structure

### Documentation (this feature)

```text
specs/001-vault-watcher-system/
├── spec.md                      # Feature specification
├── plan.md                      # This file (Phase 0-1 output)
├── research.md                  # Phase 0 output
├── data-model.md                # Phase 1 output
├── contracts/                   # Phase 1 output (if applicable)
│   └── (action item / plan schemas)
├── quickstart.md                # Phase 1 output
├── checklists/
│   └── requirements.md          # Quality validation (PASS)
└── tasks.md                     # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
# Single Python project structure
src/
├── watchers/
│   ├── base_watcher.py          # Abstract BaseWatcher class
│   ├── filesystem_watcher.py    # FilesystemWatcher implementation
│   ├── gmail_watcher.py         # GmailWatcher implementation
│   └── processed_tracker.py     # Deduplication tracker
├── vault/
│   ├── vault_manager.py         # Vault I/O operations (read/write Markdown)
│   ├── dashboard_updater.py     # Dashboard.md generation and updates
│   └── config.py                # Configuration from .env
├── models/
│   ├── action_item.py           # ActionItem entity
│   ├── plan.py                  # Plan entity
│   └── state.py                 # State transition models
└── cli.py                       # Main CLI entry point

.claude/
└── skills/
    └── process-action-items/    # Agent Skill (already created; not modified)
        ├── manifest.json        # Skill metadata
        └── prompt.md            # Skill prompt

tests/
├── test_base_watcher.py         # (Optional) Unit tests for BaseWatcher
├── test_filesystem_watcher.py   # (Optional) Unit tests for FilesystemWatcher
├── test_vault_manager.py        # (Optional) Unit tests for vault I/O
└── manual_tests.md              # Manual testing checklist

vault/                           # Obsidian vault directory (created by init)
├── Inbox/
├── Needs_Action/
├── Done/
├── Plans/
├── Logs/
├── Pending_Approval/
├── Approved/
├── Rejected/
├── Dashboard.md                 # Auto-generated
└── Company_Handbook.md          # Auto-generated with templates

.env                             # Environment variables (gitignored)
.env.example                     # Template (committed)
requirements.txt                 # Python dependencies
setup.py                         # Installation script
README.md                        # Setup and usage guide
```

**Structure Decision**: Single Python project with modular components. Watchers inherit from `BaseWatcher`; vault operations encapsulated in `vault_manager.py`; Agent Skill called externally via Claude Code. Vault directory is separate (user creates Obsidian vault separately).

## Phase 0: Research & Requirements Resolution

### Research Tasks

**RQ-001**: Watcher Pattern Implementation
- Determine optimal pattern for `BaseWatcher` abstract class
- Compare `watchdog` library capabilities for filesystem monitoring
- Document watchdog.Observer and watchdog.events patterns
- Decision: Use `watchdog.Observer` + custom BaseWatcher adapter

**RQ-002**: Gmail API Integration
- Research Gmail OAuth 2.0 desktop app flow
- Understand `google-api-python-client` and `google-auth-oauthlib` usage
- Determine token storage strategy (env var or secure store)
- Decision: OAuth 2.0 desktop flow, refresh token stored in env var

**RQ-003**: Filesystem Monitoring Best Practices
- Research efficient file system watching (polling vs events)
- Understand .md file format best practices for Obsidian
- Determine file naming conventions for action items
- Decision: Event-based monitoring; naming: `[source]_[timestamp]_[id].md`

**RQ-004**: Environment Configuration
- Research python-dotenv best practices
- Determine env vars needed (OBSIDIAN_VAULT_PATH, GMAIL_API_KEY, etc.)
- Document .env template
- Decision: python-dotenv for local config; separate .env.example for documentation

**RQ-005**: Duplicate Prevention
- Research state tracking strategies
- Compare in-memory vs file-based ID tracking
- Determine processed-ids.json schema
- Decision: File-based tracking at `/Logs/processed-ids.json` per watcher

**RQ-006**: Agent Skill Integration
- Research Claude Code Agent Skill structure
- Determine skill invocation from Python code
- Document manifest.json and prompt.md expectations
- Decision: Call skill via Claude Code API; skill located at `.claude/skills/process-action-items/`

## Phase 1: Design & Contracts

### Data Model (to be generated in data-model.md)

**Entities**:
1. **ActionItem** - Markdown file in `/Needs_Action/`
   - Fields: id, source, title, content, timestamp, processed_flag
   - Validation: Valid Markdown frontmatter; required fields present
   - Transitions: Created → Processed → Done

2. **Plan** - Markdown file in `/Plans/`
   - Fields: id, action_item_id, title, summary, steps[], priority, estimated_time, created_at
   - Validation: At least 3 numbered steps; valid checkboxes; title required
   - Transitions: Created → (manual completion) → Archived

3. **Dashboard** - Single file `Dashboard.md`
   - Fields: pending_count, completed_count, recent_actions[], last_updated, process_health
   - Validation: Numbers are non-negative; timestamps are ISO 8601
   - Transitions: Auto-updated after each action

4. **Config** - Environment variables + Company_Handbook.md
   - Fields: vault_path, watcher_type (gmail/filesystem), poll_interval, api_keys
   - Validation: Vault path exists; poll interval 1-5 minutes; API keys present for chosen watcher
   - Transitions: Static (read at startup)

### Component Designs

**Component 1: BaseWatcher** (Abstract class)
- Abstract methods: `check_for_updates()` → List[ActionItem], `create_action_file(item: ActionItem) → None`
- Attributes: `processed_ids`, `last_run_time`, `error_log`
- Responsibilities: Load processed IDs, run watcher, track state
- Integration point: Called by CLI; creates files in `/Needs_Action/`

**Component 2: FilesystemWatcher** (extends BaseWatcher)
- Monitors directory specified in env var `WATCH_DIRECTORY`
- Detects new .txt, .md files
- Creates ActionItem with filename as title, file content as body
- Implements duplicate detection: compare file hash to processed IDs

**Component 3: GmailWatcher** (extends BaseWatcher)
- Uses Gmail API with OAuth 2.0 token from env var
- Polls Gmail inbox (max every 5 minutes)
- Fetches unread emails; marks as read when processed
- Creates ActionItem with subject as title, email body as content
- Implements duplicate detection: compare email ID to processed IDs

**Component 4: ProcessedTracker**
- Manages `/Logs/processed-ids.json`
- Methods: `load()`, `add(id)`, `has(id)`, `save()`
- Schema: `{watcher_type: [id1, id2, ...], timestamp: ISO8601}`

**Component 5: VaultManager**
- Encapsulates all vault I/O
- Methods: `read_file(path)`, `write_file(path, content)`, `list_files(folder)`, `move_file(src, dest)`
- Error handling: Atomic writes; log to `/Logs/` on failure
- Initialization: Creates folder structure if missing

**Component 6: DashboardUpdater**
- Reads action items from `/Needs_Action/`
- Reads plans from `/Plans/`
- Generates Dashboard.md with:
  - Pending item count
  - Completed item count
  - Recent actions (last 24h)
  - Process health status
  - Last update timestamp

**Component 7: Agent Skill Integration**
- Call `process-action-items` skill via Claude Code
- Input: ActionItem Markdown content
- Output: Plan Markdown content
- Error handling: Log to `/Logs/` if skill fails

### Contracts (to be generated in contracts/)

**ActionItem Contract** (Markdown file in `/Needs_Action/`)
```markdown
---
id: [unique-id]
source: gmail | filesystem
created_at: [ISO8601]
processed: false
---

# [Title from email subject or filename]

**From**: [sender or source path]
**Timestamp**: [ISO8601]

[Email body or file content]
```

**Plan Contract** (Markdown file in `/Plans/`)
```markdown
---
id: [unique-id]
action_item_id: [reference to ActionItem id]
priority: high | medium | low
estimated_time: [minutes]
created_at: [ISO8601]
---

# [Title]

## Summary
[Brief overview]

## Steps
- [ ] Step 1 description
- [ ] Step 2 description
- [ ] Step 3 description
...

## Resources
[Required resources or references]
```

**Dashboard Contract** (Dashboard.md)
```markdown
# AI Employee Dashboard

**Last Updated**: [ISO8601]
**Status**: Running

## System Metrics
- **Pending Items**: [count]
- **Completed Items**: [count]
- **Recent Actions** (24h): [count]

## Recent Activity
- [timestamp] | [action] | [status]
...

## Process Health
- Watcher: Running | Error
- Last Watcher Run: [timestamp]
- Errors in last run: [count]
```

### Quickstart Guide (to be generated in quickstart.md)

Will include:
1. Prerequisites (Python 3.13, pip, Obsidian)
2. Installation steps
3. Environment setup (.env configuration)
4. Gmail OAuth setup (if Gmail watcher chosen)
5. Vault initialization
6. Running the watcher
7. Verification checklist

## Implementation Phases (7 phases)

### Phase 0: Initialization & Vault Setup (Prerequisites)
- Create vault directory structure (8 folders)
- Generate Dashboard.md template
- Generate Company_Handbook.md template
- Create .env from .env.example
- Initialize processed-ids.json

**Output**: Initialized vault ready for watcher execution

### Phase 1: BaseWatcher & Core Infrastructure
- Implement BaseWatcher abstract class
- Implement ProcessedTracker
- Implement VaultManager
- Set up logging to `/Logs/YYYY-MM-DD.json`
- Set up configuration from .env

**Output**: Foundation for watchers; vault I/O working

### Phase 2: Filesystem Watcher
- Implement FilesystemWatcher extending BaseWatcher
- Integrate watchdog.Observer
- Implement file detection and ActionItem creation
- Implement duplicate detection
- Create manual test cases

**Output**: Filesystem watcher working; creates action items

### Phase 3: Gmail Watcher (OR SKIP for Filesystem-only deployment)
- Implement GmailWatcher extending BaseWatcher
- Integrate Gmail API with OAuth 2.0 flow
- Implement email detection and ActionItem creation
- Implement duplicate detection
- Create manual test cases

**Output**: Gmail watcher working (optional for Bronze tier)

### Phase 4: Agent Skill Integration
- Call process-action-items skill from Python
- Parse Agent Skill response
- Write Plan files to `/Plans/`
- Move processed ActionItems to `/Done/`
- Error handling for skill failures

**Output**: Plan generation working via Agent Skill

### Phase 5: Dashboard Generation
- Implement DashboardUpdater
- Read and count action items
- Generate Dashboard.md with metrics
- Auto-update on each run
- Add alerts for errors

**Output**: Dashboard.md auto-updated; system visibility

### Phase 6: CLI & Manual Testing
- Implement main CLI entry point
- Create help/usage documentation
- Create manual test checklist
- Test end-to-end flow (watcher → plan → dashboard)
- Document troubleshooting

**Output**: Working CLI; Bronze tier MVP complete

### Phase 7: Documentation & Cleanup (Optional)
- Update README.md with setup guide
- Create troubleshooting guide
- Document Agent Skill integration points
- Prepare for future tiers (Silver: automated tests, process manager)

**Output**: Production-ready documentation; ready for Silver tier

## Error Handling Strategy

**Transient Errors** (retry with exponential backoff):
- Network timeout: retry 1s, 2s, 4s (max 3 attempts)
- File lock (concurrent write): retry after 1s
- Rate limit (Gmail API): retry after exponential backoff

**Authentication Errors** (halt and alert):
- Invalid OAuth token: log to `/Logs/` with CRITICAL severity; halt watcher
- Missing .env credentials: log error; halt at startup

**Validation Errors** (halt and alert):
- Malformed ActionItem: log warning; skip item; continue
- Invalid Plan response from skill: log warning; save error record; continue

**Graceful Degradation**:
- If vault write fails: log to console + `/Logs/`; queue for retry
- If Gmail API unavailable: queue items in memory; retry next run
- If skill invocation fails: create stub Plan with error message; log to `/Logs/`

## Success Metrics (from Spec SC-001 to SC-008)

- ✅ SC-001: Watcher detects items within 5 minutes
- ✅ SC-002: Claude Code reads/writes vault without errors
- ✅ SC-003: Plans have 3+ numbered steps as checkboxes
- ✅ SC-004: Dashboard updates within 60 seconds
- ✅ SC-005: Graceful error handling without crashes
- ✅ SC-006: Duplicate detection works (same item → one plan)
- ✅ SC-007: Vault initialization creates all 8 folders + 2 files
- ✅ SC-008: Batch processing 10 items in < 2 minutes

## Next Steps

1. **Phase 0**: Generate `research.md` with detailed findings for each RQ-00X
2. **Phase 1**: Generate `data-model.md` with entity schemas and contracts
3. **Phase 1**: Generate `quickstart.md` with setup guide
4. **Phase 2**: Run `/sp.tasks` to generate dependency-ordered task list
5. **Implementation**: Execute tasks in order; focus on P4 (setup) first, then P1-P3 watchers in parallel

---

**Status**: ✅ Ready for Phase 0 research. All constitution principles validated. Technical context defined. Component architecture designed.
