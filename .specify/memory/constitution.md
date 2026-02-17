# Personal AI Employee Hackathon Constitution

<!--
SYNC IMPACT REPORT
Version: 0.1.0 → 1.0.0 (MINOR: Initial constitution for Bronze tier hackathon)
New Principles: All 8 user-specified principles (Local-First, HITL, Agent Skills, Security, Autonomous Operation, Test-First, Observability, Modular Watchers)
New Sections: Technology Stack, Security Requirements, Bronze Tier Deliverables, Error Handling
Templates for review: spec-template.md, plan-template.md, tasks-template.md (referenced below)
Status: ✅ Complete - no unresolved placeholders
-->

## Core Principles

### I. Local-First Architecture (NON-NEGOTIABLE)

All application data MUST be stored locally in the Obsidian vault as the single source of truth. External APIs serve only for read and action operations; no critical state resides in external systems.

**Non-negotiable rules:**
- Vault structure mandatory: `/Inbox`, `/Needs_Action`, `/Done`, `/Plans`, `/Logs`, `/Pending_Approval`, `/Approved`, `/Rejected`
- All sensitive data (credentials, tokens, keys) MUST NEVER be committed to code or stored in the vault
- Markdown files serve as the authoritative record for all decisions, approvals, and system state
- External API responses are cached locally in appropriate vault sections for offline resilience

**Rationale:** Ensures user retains full control of data, enables offline operation, and prevents lock-in to any single cloud provider.

### II. Human-in-the-Loop (HITL) for Sensitive Actions (MANDATORY)

All sensitive actions MUST create approval request files in `/Pending_Approval` before execution. Claude Code MUST NEVER execute sensitive actions directly; approval is mandatory.

**Non-negotiable rules:**
- Sensitive actions include: payments > $50, emails to new contacts, social media replies, file deletions, credential changes
- Approval workflow: Action → `/Pending_Approval/*.md` (with parameters) → Human review → `/Approved` or `/Rejected`
- Auto-approval thresholds defined in `Company_Handbook.md` (e.g., payments ≤ $20 may auto-approve if conditions met)
- All approvals are logged with timestamp, actor, decision, and rationale
- No execution without explicit approval marker in vault

**Rationale:** Maintains human agency over consequential decisions; prevents accidental or malicious irreversible actions; builds trust in autonomous agent.

### III. Agent Skills Implementation (REQUIRED)

All AI functionality MUST be implemented as Claude Agent Skills, not hardcoded prompts or inline logic. Each skill is independently documented, versioned, and tested.

**Non-negotiable rules:**
- Every skill documented in `SKILL.md` with: purpose, inputs, outputs, error modes, approval requirements, rate limits
- Skills are composable; complex workflows chain multiple skills with explicit handoffs
- Skill changes require version bump and migration plan if breaking
- Each skill has associated unit and integration tests before deployment

**Rationale:** Ensures skills are reusable, testable, auditable, and can be updated independently; decouples AI logic from application logic.

### IV. Security and Privacy by Design

All credentials, API keys, and sensitive configuration MUST use environment variables or OS credential managers. Audit logging captures every action for compliance and debugging.

**Non-negotiable rules:**
- Credentials: Environment variables (`.env`, gitignored) or OS credential managers (never in vault or code)
- Audit logs: All actions logged to `/Logs/YYYY-MM-DD.json` with structure: `{timestamp, action_type, actor, target, parameters, approval_status, result}`
- Logs retained minimum 90 days; older logs archived securely
- Dry-run mode: `DRY_RUN=true` during development; no actual state changes in dry-run
- Rate limiting enforced: max 10 emails/hour, max 3 payments/hour per user
- Sandboxing: `DEV_MODE` flag restricts access to test data only

**Rationale:** Prevents credential leaks, enables post-incident forensics, and protects against accidental or malicious misuse.

### V. Autonomous Operation with Process Management

Watcher scripts run as background daemons with automatic restart. Transient errors are retried with exponential backoff; critical failures trigger alerts.

**Non-negotiable rules:**
- Watchers run as PM2/supervisord daemons with `max_restarts=5` and `restart_delay=5s` (exponential backoff)
- Error handling: Transient errors (network, timeouts) retry up to 3 times with exponential backoff (1s, 2s, 4s)
- Fatal errors (auth failure, validation failure) halt and alert; no auto-retry
- Watchdog monitors all critical processes; dead processes auto-restart within 30s
- Process state and health metrics logged every 5 minutes to `/Logs/YYYY-MM-DD.json`

**Rationale:** Ensures system resilience, prevents cascading failures, and enables 24/7 autonomous operation without manual intervention.

### VI. Test-First Development for Critical Paths (NON-NEGOTIABLE)

All code changes MUST be tested before commit. Critical paths (vault I/O, approval workflows, payment processing) require integration tests.

**Non-negotiable rules:**
- Red-Green-Refactor cycle: Write tests → User approves spec → Tests fail → Implement → Tests pass → Refactor
- Critical paths requiring integration tests: watcher file creation, Claude Code vault read/write, approval workflow, error handling, payment processing
- All tests automated; manual testing supplements but does not replace automated tests
- Test coverage minimum 80% for critical paths; 60% for supporting code
- Tests run on every commit; failures block merge

**Rationale:** Catches regressions early, documents expected behavior, and builds confidence in autonomous operation.

### VII. Observability and Monitoring

System health and activity MUST be visible in real-time via `Dashboard.md` and structured JSON logs. Graceful degradation ensures no data loss during API failures.

**Non-negotiable rules:**
- `Dashboard.md` updated real-time with: bank balance (from cached data), pending approval count, active projects, recent actions (last 24h), process health status
- Structured logging: All events in `/Logs/YYYY-MM-DD.json` (one JSON object per line; no pretty-printing)
- Graceful degradation: If external APIs fail (email, payment, social), queue actions locally in `/Needs_Action` for retry; never auto-retry payments
- Metrics tracked: action latency, error rates, approval times, queue depth
- Alerts triggered if: process down > 5min, error rate > 5%, approval queue > 20 items, disk space < 10%

**Rationale:** Enables rapid incident response, facilitates debugging, and ensures no data loss during transient failures.

### VIII. Modular Watcher Architecture

All watchers inherit from a `BaseWatcher` abstract class with enforced contract: `check_for_updates()` and `create_action_file(item)`. Deduplication prevents duplicate processing.

**Non-negotiable rules:**
- All watchers inherit from `BaseWatcher` (or equivalent interface)
- Abstract methods: `check_for_updates()` → returns list of new items; `create_action_file(item)` → writes to `/Needs_Action`
- Configuration via environment variables; no hardcoded values
- Deduplication: Track processed item IDs in `/Logs/processed-ids.json` (per watcher); skip items already processed
- Watchers MUST NOT directly execute actions; they MUST create action files in `/Needs_Action` or `/Pending_Approval`

**Rationale:** Ensures consistent behavior across watchers, enables rapid addition of new data sources, and prevents infinite loops.

## Technology Stack

- **Obsidian**: v1.10.6+ (vault engine and UI)
- **Claude Code**: claude-3-5-sonnet or Router (AI agent orchestration)
- **Python**: 3.13+ (watcher scripts, automation)
- **Node.js**: v24+ (CLI tools, scripting)
- **Process Manager**: PM2 or supervisord (daemon management)
- **APIs & Integration**: MCP Servers, Playwright (browser automation)
- **Logging**: Structured JSON to local files (no external log aggregation)

## Security Requirements

### Credential Management
- Environment variables: `API_KEY_*`, `DB_PASSWORD`, stored in `.env` (gitignored)
- OS credential managers: Windows Credential Manager, macOS Keychain, Linux `pass` (optional)
- Vault inspection: Never store credentials in Markdown files; store only references (e.g., "email: stored in GMAIL_CREDS")

### Sandboxing & Development Flags
- `DEV_MODE`: Restricts API calls to test endpoints; uses mock data
- `DRY_RUN`: Logs actions without executing; creates dry-run records in `/Logs`
- These flags MUST be checked before ALL state-changing operations

### Rate Limiting & Permission Boundaries
- Email: max 10 per hour per user
- Payments: max 3 per hour per user
- Auto-approval thresholds table (in Company_Handbook.md):
  - Payments ≤ $20: auto-approve if from approved vendor
  - Internal emails: auto-approve if to known contacts
  - File operations: require explicit approval for deletions

## Bronze Tier Deliverables

- ✅ Obsidian vault with folder structure (`/Inbox`, `/Needs_Action`, etc.)
- ✅ `Dashboard.md` with real-time system metrics
- ✅ `Company_Handbook.md` with business rules and auto-approval thresholds
- ✅ One working watcher (Gmail OR file system) implementing `BaseWatcher`
- ✅ Claude Code vault I/O working (read/write to markdown files)
- ✅ Basic error handling and logging infrastructure
- ✅ All AI capabilities implemented as Agent Skills (documented in `SKILL.md`)

## Error Handling

### Transient Errors (Automatic Retry)
- Network timeouts, rate limit errors, service unavailable (5xx)
- Retry strategy: Exponential backoff (1s, 2s, 4s); max 3 attempts
- Log each retry with timestamp and error details

### Authentication Errors (Halt & Alert)
- Invalid credentials, expired tokens, permission denied
- No retry; log to `/Logs` with SEVERITY=CRITICAL; trigger alert

### Validation Errors (Halt & Alert)
- Invalid input format, missing required fields, constraint violations
- No retry; create error record in `/Logs`; notify user in vault

### Graceful Degradation
- If external API unavailable: queue action in `/Needs_Action` for later retry
- If vault write fails: log to console + attempt to write to fallback location
- If approval workflow stalls: escalate to human via alert after 24h

## Governance

**Amendment Procedure:**
- Proposed amendments MUST be documented with: rationale, impact on existing features, migration plan, version bump
- Amendments require user consent before implementation
- Version bumps follow semantic versioning:
  - **MAJOR** (X.0.0): Backward-incompatible principle removals or redefinitions
  - **MINOR** (0.X.0): New principles or materially expanded guidance
  - **PATCH** (0.0.X): Clarifications, wording, typo fixes, non-semantic refinements

**Compliance Review:**
- Monthly review of `/Logs` for policy violations (rate limit breaches, failed approvals, etc.)
- Quarterly review of constitution alignment with project goals
- Any deviations MUST be addressed in next amendment cycle

**Runtime Guidance:**
- This constitution is the authoritative source for development principles
- Runtime guidance (e.g., `CLAUDE.md`, skill documentation, runbooks) MUST align with these principles or justify deviations explicitly

**Version**: 1.0.0 | **Ratified**: 2026-02-14 | **Last Amended**: 2026-02-14
