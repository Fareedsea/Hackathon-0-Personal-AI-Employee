# Implementation Tasks: Bronze Tier Personal AI Employee - Vault Watcher System

**Feature**: 001-vault-watcher-system | **Date**: 2026-02-14 | **Status**: Ready for Implementation

**Specification**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

---

## Executive Summary

**Total Tasks**: 38 executable tasks organized into 7 phases
**Task Organization**: By user story with clear dependencies and parallel opportunities
**MVP Scope**: Phases 1-4 (Setup + Foundational + US1 Watcher + US2 Skill) = ~25 tasks = 12-15 hours
**Full Bronze Tier**: All 7 phases = ~38 tasks = 18-22 hours

### Phase Overview

| Phase | User Story | Tasks | Parallel | Est. Duration | Checkpoint |
|-------|-----------|-------|----------|--------------|-----------|
| 1 | Setup | 5 | 3 | 2-3h | `python -m pip list` shows all deps |
| 2 | Foundational | 5 | 2 | 2-3h | `from src.watchers import BaseWatcher` works |
| 3 | US1 Watcher | 9 | 2 | 3-4h | Watcher creates action item in `/Needs_Action/` |
| 4 | US2 Skill | 5 | 0 | 2-3h | Process-action-items skill generates plan |
| 5 | US3 Dashboard | 5 | 0 | 2-3h | Dashboard.md updates with metrics |
| 6 | US4 Vault | 4 | 0 | 1-2h | Vault structure initialized; templates created |
| 7 | Polish | 5 | 2 | 2-3h | Error handling; documentation; cleanup |

---

## Phase 1: Setup (Project Initialization)

**Goal**: Establish project structure, dependencies, and local development environment

**Independent Test**: Run `python -m pip list` and verify all required packages installed; run `python src/cli.py --help` without errors

**Acceptance Criteria**:
- ✅ All 5 dependencies installed
- ✅ Python 3.13+ verified
- ✅ Project structure created
- ✅ `.env` configured locally
- ✅ `requirements.txt` committed

### Tasks

- [x] T001 Create project structure per plan.md (folders: src/, tests/, vault/, .claude/skills/)
- [x] T002 [P] Create `requirements.txt` with dependencies: watchdog, google-api-python-client, google-auth-oauthlib, python-dotenv, pyyaml
- [x] T003 [P] Create `.env.example` with all required variables (OBSIDIAN_VAULT_PATH, WATCHER_TYPE, GMAIL_REFRESH_TOKEN, etc.)
- [x] T004 [P] Create `setup.py` for package installation (basic setuptools config)
- [x] T005 Create `README.md` with quickstart link to `specs/001-vault-watcher-system/quickstart.md`

---

## Phase 2: Foundational Infrastructure (Blocking Prerequisites)

**Goal**: Build core infrastructure that all user stories depend on; all must complete before Phase 3+

**Independent Test**: Import all foundational modules without errors; verify config loads from `.env`; verify vault I/O works

**Acceptance Criteria**:
- ✅ BaseWatcher abstract class defined and importable
- ✅ ProcessedTracker loads/saves JSON without corruption
- ✅ VaultManager reads/writes Markdown files
- ✅ Config system loads environment variables
- ✅ Logging system writes to `/Logs/YYYY-MM-DD.json`

### Tasks

- [x] T006 [P] Create `src/models/action_item.py` with ActionItem dataclass (id, source, created_at, processed, title, content, metadata)
- [x] T007 [P] Create `src/models/plan.py` with Plan dataclass (id, action_item_id, priority, estimated_time, steps, created_at, completed)
- [x] T008 Create `src/watchers/base_watcher.py` with BaseWatcher abstract class (check_for_updates(), create_action_file(), run())
- [x] T009 Create `src/watchers/processed_tracker.py` with ProcessedTracker (load, save, has, add methods for deduplication)
- [x] T010 Create `src/vault/config.py` to load .env variables and validate (OBSIDIAN_VAULT_PATH exists, WATCHER_TYPE is valid, etc.)

---

## Phase 3: User Story 1 - Watcher Detects New Items (P1)

**Goal**: Implement watcher that automatically detects new items from external source (Gmail OR filesystem) and creates action item files in vault

**User Story Priority**: P1 (foundational capability; without watcher, no items to process)

**Independent Test**:
- Filesystem watcher: Create new file in WATCH_DIRECTORY; verify action item appears in `/Needs_Action/` within 10 seconds
- Gmail watcher: Send test email to self; mark unread; verify action item appears in `/Needs_Action/` within 5 minutes
- Duplicate prevention: Create same item twice; verify only one action item created (second skipped)

**Acceptance Criteria**:
- ✅ Watcher detects items from configured source
- ✅ Action item files created in `/Needs_Action/` with correct format: `[source]_[timestamp]_[id].md`
- ✅ Action item has YAML frontmatter (id, source, created_at, processed)
- ✅ Duplicate detection works (same item processed twice = only one action item)
- ✅ Errors logged to `/Logs/YYYY-MM-DD.json` without crashing watcher

### Tasks

- [ ] T011 [P] [US1] Create `src/watchers/filesystem_watcher.py` implementing FilesystemWatcher(BaseWatcher) with watchdog.Observer integration
- [ ] T012 [P] [US1] Implement FilesystemWatcher.check_for_updates() to detect new .md and .txt files in WATCH_DIRECTORY
- [ ] T013 [US1] Implement FilesystemWatcher.create_action_file() to write Markdown file to `/Needs_Action/` with YAML frontmatter (id, source, created_at, processed)
- [ ] T014 [P] [US1] Create `src/watchers/gmail_watcher.py` implementing GmailWatcher(BaseWatcher) with Gmail API integration
- [ ] T015 [US1] Implement GmailWatcher.check_for_updates() using google-api-python-client to fetch unread emails
- [ ] T016 [US1] Implement GmailWatcher.authenticate() for OAuth 2.0 desktop app flow (opens browser, saves refresh token to GMAIL_REFRESH_TOKEN)
- [ ] T017 [US1] Implement GmailWatcher.create_action_file() to write email as Markdown to `/Needs_Action/` with subject, sender, timestamp
- [ ] T018 [US1] Create `src/vault/vault_manager.py` with VaultManager class (read_file, write_file, list_files, move_file methods for vault I/O)
- [ ] T019 [US1] Implement VaultManager with atomic file writes (write to temp file, rename) to prevent corruption during concurrent access
- [ ] T020 [US1] Implement duplicate prevention in watchers: load ProcessedTracker, check if item ID exists, skip if duplicate, add to tracker after creation
- [ ] T021 [US1] Create `src/cli.py` with CLI entry point (argparse): `python src/cli.py watch` (runs watcher), `python src/cli.py watch-once` (single run)

---

## Phase 4: User Story 2 - Claude Code Processes Action Items (P2)

**Goal**: Integrate with process-action-items Agent Skill to transform action items into structured execution plans

**User Story Priority**: P2 (depends on US1; core reasoning capability)

**Independent Test**:
- Manually create test action item in `/Needs_Action/`
- Run process step
- Verify Plan file created in `/Plans/` with: title, summary, 3+ steps (checkboxes), priority, estimated_time
- Verify original action item moved to `/Done/`

**Acceptance Criteria**:
- ✅ Reads all action items from `/Needs_Action/`
- ✅ Calls process-action-items Agent Skill for each item
- ✅ Plan created in `/Plans/` with correct format: `Plan_[timestamp]_[action_item_id].md`
- ✅ Plan has YAML frontmatter (id, action_item_id, priority, estimated_time, created_at)
- ✅ Plan has at least 3 numbered steps formatted as `- [ ] Step description`
- ✅ Original action item moved to `/Done/` after plan creation
- ✅ Errors logged without crashing; stub plan created on skill failure

### Tasks

- [ ] T022 [US2] Create `src/skills/skill_client.py` with SkillClient class for calling process-action-items skill
- [ ] T023 [US2] Implement SkillClient.process_action_item(action_item_content: str) → str to invoke skill and return plan Markdown
- [ ] T024 [US2] Create `src/vault/plan_processor.py` with PlanProcessor class to orchestrate: read action items → call skill → write plans → move to /Done/
- [ ] T025 [US2] Implement PlanProcessor.process_all() to read action items from `/Needs_Action/`, call skill for each, write to `/Plans/`, move to `/Done/`
- [ ] T026 [US2] Implement error handling in PlanProcessor: log errors to `/Logs/`; create stub plan with error message if skill fails; continue processing next item
- [ ] T027 [US2] Add CLI command: `python src/cli.py process` (processes action items into plans using Agent Skill)

---

## Phase 5: User Story 3 - Dashboard Shows System Status (P3)

**Goal**: Create real-time dashboard that displays pending items, completed items, recent activity, and system health

**User Story Priority**: P3 (visibility only; core functionality works without it)

**Independent Test**:
- Run initialization
- Create test action item
- Process into plan
- Check Dashboard.md
- Verify: pending count = 1, completed count = 0, recent activity shows test item

**Acceptance Criteria**:
- ✅ Dashboard.md exists and is readable
- ✅ Dashboard shows: pending item count, completed item count, recent activity (last 10 actions), process health status
- ✅ Dashboard updates within 60 seconds after action item creation or plan completion
- ✅ Recent activity table has columns: Time, Action, Status
- ✅ Process health shows component status (Watcher, Plan Generator, etc.)

### Tasks

- [ ] T028 [US3] Create `src/vault/dashboard_updater.py` with DashboardUpdater class
- [ ] T029 [US3] Implement DashboardUpdater.count_pending_items() to count .md files in `/Needs_Action/`
- [ ] T030 [US3] Implement DashboardUpdater.count_completed_items() to count files moved to `/Done/` (from audit log)
- [ ] T031 [US3] Implement DashboardUpdater.get_recent_activity() to read audit log and return last 10 actions with timestamps
- [ ] T032 [US3] Implement DashboardUpdater.get_process_health() to check watcher and skill component status from recent logs
- [ ] T033 [US3] Implement DashboardUpdater.generate_dashboard() to write Dashboard.md with all metrics, activity log, and health status
- [ ] T034 [US3] Add CLI command: `python src/cli.py update-dashboard` (force-update Dashboard.md immediately)

---

## Phase 6: User Story 4 - Vault Setup and Configuration (P4)

**Goal**: Initialize Obsidian vault with required folder structure and template files

**User Story Priority**: P4 (prerequisite for dev/testing; no direct user value)

**Independent Test**:
- Run: `python src/cli.py init --vault-path /tmp/test_vault`
- Check: all 8 folders exist (Inbox, Needs_Action, Done, Plans, Logs, Pending_Approval, Approved, Rejected)
- Check: Dashboard.md and Company_Handbook.md created with valid content

**Acceptance Criteria**:
- ✅ All 8 required folders created in vault
- ✅ Dashboard.md created with template (0 pending, 0 completed, empty activity)
- ✅ Company_Handbook.md created with template (system config, priority definitions, contact directory placeholders)
- ✅ `/Logs/processed-ids.json` initialized with empty structure
- ✅ No errors if folders already exist (idempotent)

### Tasks

- [ ] T035 [US4] Create `src/vault/initializer.py` with VaultInitializer class
- [ ] T036 [US4] Implement VaultInitializer.create_folder_structure() to create all 8 required folders (use os.makedirs, ignore if exist)
- [ ] T037 [US4] Implement VaultInitializer.create_dashboard_template() to write initial Dashboard.md with 0 counts and empty activity
- [ ] T038 [US4] Implement VaultInitializer.create_handbook_template() to write initial Company_Handbook.md with section stubs (System Configuration, Business Rules, Priority Levels, Contact Directory)
- [ ] T039 [US4] Add CLI command: `python src/cli.py init` (initializes vault structure and templates)

---

## Phase 7: Polish & Cross-Cutting Concerns

**Goal**: Error handling, logging, documentation, and cleanup for production readiness

**Acceptance Criteria**:
- ✅ All error modes handled gracefully (no crashes)
- ✅ Audit logging captures all actions
- ✅ Manual testing checklist created and passed
- ✅ README.md updated with usage instructions
- ✅ Code follows project conventions

### Tasks

- [ ] T040 [P] Create `src/logging_config.py` to set up structured JSON logging to `/Logs/YYYY-MM-DD.json` (one JSON object per line)
- [ ] T041 [P] Implement error handling throughout codebase: exponential backoff for transient errors (network, timeouts); log all errors to `/Logs/`; graceful degradation (continue processing on non-fatal errors)
- [ ] T042 Create `tests/manual_tests.md` with comprehensive manual testing checklist:
  - Test filesystem watcher (create new file; verify action item created)
  - Test Gmail watcher (send email; mark unread; verify action item created)
  - Test duplicate detection (process same item twice; verify only one plan)
  - Test plan generation (manually create action item; verify plan created with steps)
  - Test dashboard (verify all metrics display correctly)
- [ ] T043 [P] Update `README.md` with: project overview, setup instructions (pointing to quickstart.md), CLI usage, troubleshooting section
- [ ] T044 Update `.gitignore` to exclude: `.env`, `__pycache__/`, `.pytest_cache/`, `*.pyc`, `vault/` (local vault directory)

---

## Task Execution Guide

### Quick Start (MVP: ~15 hours)

**Minimum Viable Product (Bronze Tier MVP)**: Phases 1-4

Execute in this order:
1. **Phase 1** (Setup): T001-T005 (all can run in parallel after T001)
2. **Phase 2** (Foundational): T006-T010 (T006-T007 parallel; T008-T010 sequential after models)
3. **Phase 3** (Watcher): T011-T021 (T011-T012 and T014-T015 parallel; rest sequential)
4. **Phase 4** (Skill): T022-T027 (sequential; depends on Phase 3)
5. **Checkpoint**: Run `python src/cli.py watch` and manually test end-to-end

### Full Bronze Tier (~22 hours)

Add Phases 5-7 after MVP works:
5. **Phase 5** (Dashboard): T028-T034 (sequential)
6. **Phase 6** (Vault Init): T035-T039 (sequential)
7. **Phase 7** (Polish): T040-T044 (T040-T041 parallel; rest sequential)
8. **Final Test**: Run all manual tests from T042

### Parallel Execution Opportunities

Within each phase, these tasks can run in parallel:

**Phase 1**: T002-T005 (after T001 creates structure)
```
T001 → [T002, T003, T004, T005]
```

**Phase 2**: T006-T007, then T008-T010
```
[T006, T007] → [T008, T009, T010]
```

**Phase 3**: T011-T012 and T014-T015 can run in parallel
```
[T011, T014] → [T012, T015] → [T013, T016, T017] → T018 → T019 → T020 → T021
```

**Phase 7**: T040-T041 parallel, rest sequential
```
[T040, T041] → T042 → T043 → T044
```

### Dependency Graph

```
Phase 1 (Setup)
    ↓
Phase 2 (Foundational)
    ↓
Phase 3 (US1 Watcher) ─→ Phase 4 (US2 Skill) ──┐
    ↓                                            ↓
Phase 5 (US3 Dashboard) ← ─ ─ ─ ─ ─ ─ ─ ─ ─ Phase 4
    ↓
Phase 6 (US4 Vault Init) can run in parallel with Phases 3-5
    ↓
Phase 7 (Polish)
```

---

## Testing Strategy

**Manual Testing Focus** (per Bronze tier requirements):

### Test Scenario 1: Filesystem Watcher
1. Set `WATCHER_TYPE=filesystem` in `.env`
2. Set `WATCH_DIRECTORY=/tmp/watch_test`
3. Create new file: `echo "Test task" > /tmp/watch_test/task.txt`
4. Run watcher: `python src/cli.py watch-once`
5. Verify: Action item created in `/Needs_Action/filesystem_*.md`
6. Expected: File contains task.txt content with frontmatter

### Test Scenario 2: Plan Generation
1. Manually create: `/vault/Needs_Action/test_action.md` with sample content
2. Run processor: `python src/cli.py process`
3. Verify: Plan created in `/Plans/Plan_*.md`
4. Expected: Plan has title, summary, 3+ steps with checkboxes, priority, estimated_time

### Test Scenario 3: Dashboard Update
1. Create test action item (Scenario 1)
2. Process into plan (Scenario 2)
3. Run dashboard: `python src/cli.py update-dashboard`
4. Check: `/Dashboard.md` shows pending_count=1, completed_count=0
5. Verify: Recent activity log shows both actions

### Test Scenario 4: Duplicate Prevention
1. Create action item (Scenario 1)
2. Run watcher again: `python src/cli.py watch-once`
3. Verify: No new action item created (duplicate detected)
4. Check: `/Logs/processed-ids.json` contains item ID

### Test Scenario 5: Error Handling
1. Set invalid `OBSIDIAN_VAULT_PATH` in `.env`
2. Run CLI: `python src/cli.py init`
3. Expected: Graceful error message (not crash); error logged to `/Logs/`
4. Verify: Error is readable and actionable

---

## File Checklist (Implementation Artifacts)

### Source Code Files Created

```
src/
├── __init__.py
├── cli.py                        ← T021
├── models/
│   ├── __init__.py
│   ├── action_item.py           ← T006
│   ├── plan.py                  ← T007
│   └── state.py                 (optional: state transition models)
├── watchers/
│   ├── __init__.py
│   ├── base_watcher.py          ← T008
│   ├── filesystem_watcher.py    ← T011-T013
│   ├── gmail_watcher.py         ← T014-T017
│   └── processed_tracker.py     ← T009
├── vault/
│   ├── __init__.py
│   ├── config.py                ← T010
│   ├── vault_manager.py         ← T018-T019
│   ├── initializer.py           ← T035-T038
│   ├── plan_processor.py        ← T024-T026
│   ├── dashboard_updater.py     ← T028-T033
│   └── logging_config.py        ← T040
└── skills/
    └── skill_client.py          ← T022-T023

tests/
├── manual_tests.md              ← T042
└── (optional: test_*.py files)

Root:
├── requirements.txt             ← T002
├── setup.py                     ← T004
├── .env.example                 ← T003
├── README.md                    ← T005, T043
└── .gitignore                   ← T044
```

---

## Success Metrics

### By Phase

| Phase | Success Metric |
|-------|---|
| 1 | `pip list` shows all 5 dependencies |
| 2 | `from src.watchers import BaseWatcher` imports without error |
| 3 | Action item file created in `/Needs_Action/` within 10 sec (filesystem) or 5 min (Gmail) |
| 4 | Plan file created in `/Plans/` with 3+ steps; action item moved to `/Done/` |
| 5 | Dashboard.md shows correct pending/completed counts and recent activity |
| 6 | All 8 folders exist; Dashboard.md and Company_Handbook.md created with templates |
| 7 | All manual test scenarios pass; no crashes; all errors logged gracefully |

### By User Story

| Story | Independent Test | Success Criteria |
|-------|---|---|
| US1 | New file/email → action item created | Files appear in `/Needs_Action/` with correct format; duplicates skipped |
| US2 | Action item → plan created | Plan files in `/Plans/` with 3+ steps and checkboxes; originals moved to `/Done/` |
| US3 | Item created → dashboard updates | Dashboard.md shows accurate counts and recent activity within 60 sec |
| US4 | Init command runs | All 8 folders exist; 2 template files created; idempotent |

---

## Estimated Time Breakdown

| Phase | Tasks | Complexity | Hours | Parallelizable |
|-------|-------|-----------|-------|---|
| 1 Setup | 5 | Low | 2-3 | 80% |
| 2 Foundational | 5 | Medium | 2-3 | 40% |
| 3 Watcher (US1) | 9 | Medium | 3-4 | 30% |
| 4 Skill (US2) | 5 | Medium | 2-3 | 0% |
| 5 Dashboard (US3) | 5 | Low | 2-3 | 0% |
| 6 Vault Init (US4) | 4 | Low | 1-2 | 0% |
| 7 Polish | 5 | Low | 2-3 | 40% |
| **Total** | **38** | - | **15-21h** | - |

---

## Implementation Notes

### Key Assumptions

1. Obsidian vault already exists at OBSIDIAN_VAULT_PATH (system does not create vault, only folder structure inside it)
2. For Gmail watcher: User will run OAuth flow once; token stored in GMAIL_REFRESH_TOKEN env var
3. For filesystem watcher: User specifies directory to monitor via WATCH_DIRECTORY env var
4. Manual testing acceptable for Bronze tier (no automated test framework required)
5. Single watcher runs per deployment (choose Gmail OR filesystem, not both)

### Common Pitfalls to Avoid

- Do NOT commit `.env` file (use `.env.example` instead)
- Do NOT hardcode API keys or secrets in code
- Do NOT crash on transient errors; log and retry
- Do NOT assume Obsidian vault exists; validate it does
- Do NOT forget atomic file writes (write to temp, rename)
- Do NOT forget to update processed IDs tracker after creating action items
- Do NOT process the same item twice (check deduplication)

### Bronze Tier Scope Boundaries

**IN Scope**:
- Reading from Gmail/filesystem
- Creating action item files in vault
- Calling Agent Skill to generate plans
- Updating Dashboard.md with metrics
- Logging all actions

**OUT of Scope**:
- Sending emails or making external API writes
- Multi-user support or access control
- Real-time Obsidian Cloud sync (local only)
- Automated test suite (manual testing OK)
- Process manager setup (user manages daemon separately)
- HITL approval workflow (future tier; read-only for Bronze)

---

## Next Steps After Implementation

1. **Test**: Run all 5 manual test scenarios from T042
2. **Document**: Update README.md with final usage instructions
3. **Commit**: Push all code to feature branch
4. **Create PR**: Submit `001-vault-watcher-system` branch for review
5. **Plan Silver Tier**: HITL approval workflow, automated tests, process manager integration

---

**Status**: ✅ Tasks ready for implementation. All 38 tasks are executable and specific with file paths. MVP (Phases 1-4, ~25 tasks) can be completed in 12-15 hours.

**Start with**: T001 (Create project structure), then follow phase order in "Quick Start" section above.
