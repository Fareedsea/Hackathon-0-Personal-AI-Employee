---
id: 001
title: Specify Bronze tier vault watcher system
stage: spec
date: 2026-02-14
surface: agent
model: claude-haiku-4-5-20251001
feature: 001-vault-watcher-system
branch: 001-vault-watcher-system
user: unknown
command: /sp.specify
labels: ["bronze-tier", "vault", "watcher", "action-items"]
links:
  spec: /specs/001-vault-watcher-system/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-vault-watcher-system/spec.md
  - specs/001-vault-watcher-system/checklists/requirements.md
tests:
  - N/A (specification phase - no code tests)
---

## Prompt

Build a Bronze tier Personal AI Employee system that processes action items discovered by watchers (Gmail or filesystem) and creates actionable plans using Claude Code. The system operates entirely within an Obsidian vault using local Markdown files.

**Core Components**:
1. Obsidian vault with required folder structure (`/Inbox`, `/Needs_Action`, `/Done`) and essential files (`Dashboard.md`, `Company_Handbook.md`)
2. One working watcher (Gmail OR filesystem) that monitors external sources and creates `.md` action item files in `/Needs_Action/` folder when new items are detected
3. Claude Code integration that reads action items from `/Needs_Action/`, analyzes them using `Company_Handbook.md` rules, creates structured `Plan.md` files in `/Plans/` folder, and updates `Dashboard.md` with system status
4. Process-action-items Agent Skill that handles the analysis and plan creation workflow
5. Basic error handling and logging

**Bronze Tier Constraints**:
- All operations are read-only within the vault (no external actions like sending emails or payments)
- One watcher is sufficient (Gmail OR filesystem, not both required)
- Process management (PM2/watchdog) is optional
- Manual testing is acceptable (automated tests recommended but not required)
- No MCP servers required for actions (vault I/O only)

**User Goals**:
- Automatically detect new emails or files that need attention
- Get structured, actionable plans created by Claude Code
- View system status and recent activity in a dashboard
- Have processed items automatically archived

**Success Criteria**:
- Watcher successfully creates action item files in `/Needs_Action/`
- Claude Code can read from and write to the vault
- Plans are created with clear, actionable checkboxes
- Dashboard reflects current system state
- System handles common errors gracefully without crashing

## Response snapshot

Created feature specification for Bronze Tier Personal AI Employee Vault Watcher System:

**4 User Stories** (prioritized P1-P4):
1. Watcher Detects New Items (P1) - foundational capability for detecting emails/files
2. Claude Code Processes Action Items (P2) - transforms items into plans
3. Dashboard Shows System Status (P3) - visibility into system health
4. Vault Setup and Configuration (P4) - infrastructure prerequisite

**14 Functional Requirements** (FR-001 to FR-014):
- Watcher monitoring and duplicate prevention (FR-001 to FR-003)
- Claude Code integration and Agent Skills (FR-004 to FR-008)
- Dashboard and logging (FR-008 to FR-009)
- Error handling and vault initialization (FR-010 to FR-012)
- Security and credentials management (FR-013)
- Agent Skills encapsulation (FR-014)

**8 Success Criteria** (SC-001 to SC-008):
- Watcher detects items within 5 minutes (SC-001)
- Claude Code reads/writes vault without errors (SC-002)
- Plans have actionable checkboxes (SC-003)
- Dashboard auto-updates within 60 seconds (SC-004)
- Graceful error handling (SC-005)
- Duplicate detection works (SC-006)
- Vault initialization creates all folders (SC-007)
- Batch processing 10+ items (SC-008)

**5 Edge Cases** documented with specific handling (network timeouts, malformed data, sync collisions, large volumes, partial processing)

**6 Assumptions** for Bronze tier: vault pre-exists, Gmail OAuth provided, read-only scope, manual testing OK, single watcher, no process manager required

**Quality Checklist**: All PASS
- ✅ No implementation details (no specific APIs, languages, frameworks)
- ✅ Focused on user value and business outcomes
- ✅ Written for non-technical stakeholders
- ✅ All mandatory sections complete
- ✅ No [NEEDS CLARIFICATION] markers
- ✅ All requirements testable and unambiguous
- ✅ Success criteria are measurable and technology-agnostic
- ✅ All acceptance scenarios defined
- ✅ Scope clearly bounded with Out of Scope section
- ✅ No implementation details in success criteria

## Outcome

- ✅ Impact: High - Comprehensive specification for Bronze tier hackathon deliverable; enables phased, independent implementation
- 🧪 Tests: N/A (specification phase); quality checklist validates completeness
- 📁 Files: specs/001-vault-watcher-system/spec.md, specs/001-vault-watcher-system/checklists/requirements.md
- 🔁 Next prompts: (1) /sp.plan to create implementation architecture; (2) /sp.tasks to generate dependency-ordered tasks; (3) Begin implementation with P4 (setup) first
- 🧠 Reflection: Specification balances ambition (Claude Code reasoning, multi-source watchers) with Bronze tier realism (read-only, single watcher, manual testing). User stories are independently testable; each story represents one user journey that can be developed and deployed independently. Success criteria are measurable and verifiable without knowing implementation details.

## Evaluation notes (flywheel)

- Failure modes observed: None - user provided detailed requirements; spec filled all sections accurately
- Graders run and results (PASS/FAIL): Quality checklist - all PASS (content quality, requirement completeness, feature readiness, technology agnostic)
- Prompt variant (if applicable): N/A - single variant; user requirements comprehensive
- Next experiment (smallest change to try): Create implementation plan (/sp.plan) focusing on P4 (vault setup) as critical path item, then identify P1-P3 parallelization opportunities