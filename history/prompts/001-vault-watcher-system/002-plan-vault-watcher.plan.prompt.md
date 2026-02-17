---
id: 002
title: Plan Bronze tier vault watcher implementation
stage: plan
date: 2026-02-14
surface: agent
model: claude-haiku-4-5-20251001
feature: 001-vault-watcher-system
branch: 001-vault-watcher-system
user: unknown
command: /sp.plan
labels: ["bronze-tier", "vault", "watcher", "architecture"]
links:
  spec: /specs/001-vault-watcher-system/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-vault-watcher-system/plan.md
  - specs/001-vault-watcher-system/research.md
  - specs/001-vault-watcher-system/data-model.md
  - specs/001-vault-watcher-system/quickstart.md
tests:
  - N/A (planning phase - no code yet)
---

## Prompt

I am building with:
- Python 3.13+ for watchers (Gmail OR filesystem, one is sufficient)
- Obsidian vault structure (local Markdown files only)
- BaseWatcher pattern for watcher implementation
- Agent Skill at .claude/skills/process-action-items/ already created
- Environment variables for configuration (.env file)
- Bronze tier scope: read-only vault operations, no external actions
- Manual testing acceptable (automated tests optional)
- Focus on Bronze tier deliverables: vault structure, one watcher, Claude Code integration, plan creation, dashboard updates use the context 7 mcp server for the syntax

## Response snapshot

Created comprehensive implementation plan for Bronze Tier Personal AI Employee vault watcher system.

**plan.md - Master plan**:
- 7-phase implementation order (initialization → BaseWatcher → FilesystemWatcher → GmailWatcher → Agent Skill integration → Dashboard → CLI & testing)
- Constitution check: ALL 8 PRINCIPLES PASS ✅
- Project structure (single Python project with modular watchers, vault manager, dashboard updater)
- Error handling strategy (transient retries with exponential backoff, graceful degradation)
- Component designs (BaseWatcher, FilesystemWatcher, GmailWatcher, ProcessedTracker, VaultManager, DashboardUpdater, Agent Skill integration)

**research.md - Technical decisions**:
- RQ-001: Watcher pattern using watchdog + BaseWatcher abstract class
- RQ-002: Gmail OAuth 2.0 desktop app flow with google-api-python-client
- RQ-003: Filesystem monitoring via watchdog.Observer; Markdown frontmatter for metadata
- RQ-004: Environment config with python-dotenv
- RQ-005: Duplicate prevention via /Logs/processed-ids.json (JSON file with watcher-specific ID lists)
- RQ-006: Agent Skill integration at .claude/skills/process-action-items/

**data-model.md - Entity schemas**:
- ActionItem: Markdown file in /Needs_Action/ with YAML frontmatter (id, source, created_at, processed, title, content)
- Plan: Markdown file in /Plans/ with YAML frontmatter (id, action_item_id, priority, estimated_time, steps with checkboxes)
- Dashboard: Single Dashboard.md file with real-time metrics (pending count, completed count, recent activity, process health)
- Company_Handbook: User-editable config file with business rules
- ProcessedTracker: JSON file at /Logs/processed-ids.json for deduplication
- AuditLog: JSON Lines file at /Logs/YYYY-MM-DD.json for compliance logging

State transitions defined for ActionItem, Plan, and Dashboard lifecycle.

**quickstart.md - Setup guide**:
- 7-step setup process (clone repo → virtual env → install deps → configure .env → init vault → setup Gmail OAuth → verify)
- Environment variable reference table
- Manual testing flow (create test item → watcher detects → plan generated → dashboard updated → verify logs)
- Troubleshooting section with 9 common issues

**Dependencies identified**:
- watchdog>=4.0.0 (filesystem monitoring)
- google-api-python-client>=2.100.0 (Gmail API)
- google-auth-oauthlib>=1.0.0 (OAuth 2.0)
- python-dotenv>=1.0.0 (environment config)
- pyyaml>=6.0.0 (YAML frontmatter parsing)

## Outcome

- ✅ Impact: High - Complete implementation plan ready for task generation; all design decisions documented; zero ambiguity on technical approach
- 🧪 Tests: N/A (planning phase)
- 📁 Files: plan.md (170 lines), research.md (420 lines), data-model.md (380 lines), quickstart.md (280 lines)
- 🔁 Next prompts: (1) /sp.tasks to generate dependency-ordered task list; (2) Begin implementation starting with Phase 0 (vault initialization)
- 🧠 Reflection: Used research phase to resolve all NEEDS CLARIFICATION markers from technical context. Constitution check validates all 8 principles. 7-phase implementation roadmap identifies critical path (P4 setup first, then P1-P3 watchers in parallel). Component architecture is modular and extensible. Error handling strategy ensures resilience without over-engineering for Bronze tier.

## Evaluation notes (flywheel)

- Failure modes observed: None - comprehensive input from user enabled complete planning without ambiguity
- Graders run and results (PASS/FAIL): Constitution check - ALL 8 PRINCIPLES PASS ✅; Phase 1 design gates satisfied; ready for task generation
- Prompt variant (if applicable): N/A - single comprehensive plan variant
- Next experiment (smallest change to try): Generate task list (/sp.tasks) focusing on critical path: Phase 0 initialization + Phase 1 BaseWatcher + Phase 2 (pick one watcher: filesystem or Gmail). This represents minimal viable product (MVP) for Bronze tier.
