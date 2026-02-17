# Data Model: Vault Watcher System

**Feature**: 001-vault-watcher-system | **Date**: 2026-02-14 | **Phase**: 1 (Design)

This document defines the data entities, schemas, validation rules, and state transitions for the Bronze tier vault watcher system.

## Core Entities

### 1. ActionItem

**Purpose**: Represents a work item detected by a watcher and awaiting processing.

**Storage**: Markdown file in `/Needs_Action/` folder; filename format: `[source]_[timestamp]_[id].md`

**Schema** (Markdown with YAML frontmatter):

```markdown
---
id: abc123_20260214_gmail_msg1
source: gmail | filesystem
created_at: 2026-02-14T11:30:45Z
processed: false
---

# [Title from email subject or filename]

**Source Details**: [sender email or file path]
**Timestamp**: [When detected]

[Email body or file content]
```

**Fields**:
- `id` (string, required): Unique identifier format: `{source}_{timestamp}_{unique_id}`
  - Example: `gmail_20260214_msg_abc123`
  - Example: `filesystem_20260214_file_xyz789`
- `source` (enum: `gmail` | `filesystem`, required): Which watcher detected this item
- `created_at` (ISO 8601 datetime, required): When the action item was created
- `processed` (boolean, required): Whether this item has been processed into a plan
- `title` (string, required): Markdown H1 heading; subject of email or filename
- `content` (string, required): Body of email or file content
- `metadata` (optional): Additional fields depending on source:
  - Gmail: `from`, `email_id`, `message_id`, `labels`
  - Filesystem: `file_path`, `file_size`, `file_hash`

**Validation Rules**:
- All required fields MUST be present
- `id` MUST be unique across all action items (checked against `/Logs/processed-ids.json`)
- `created_at` MUST be valid ISO 8601 format
- `source` MUST match one of the enum values
- `title` MUST not be empty
- File MUST be valid Markdown with YAML frontmatter

**State Transitions**:
```
ActionItem States:
┌─────────────┐
│   Created   │  (file written to /Needs_Action/)
└──────┬──────┘
       │ watcher detects
       ▼
┌─────────────┐
│  Detected   │  (in /Needs_Action/; not yet processed)
└──────┬──────┘
       │ process-action-items skill called
       ▼
┌─────────────┐
│  Processing │  (Claude Code analyzing; temporary state)
└──────┬──────┘
       │ skill returns plan
       ▼
┌─────────────┐
│  Processed  │  (move to /Done/; Plan created in /Plans/)
└─────────────┘
```

**Example File**:
```markdown
---
id: gmail_20260214_msg_abc123
source: gmail
created_at: 2026-02-14T11:30:45Z
processed: false
---

# Meeting reminder: Project kickoff tomorrow 2 PM

**From**: alice@company.com
**Email ID**: msg_abc123
**Timestamp**: 2026-02-14T11:30:45Z

Hi there,

Just a reminder that we have the project kickoff meeting tomorrow at 2 PM EST.
Please confirm your attendance and let me know if you have any blocking issues.

Looking forward to it!

Best,
Alice
```

---

### 2. Plan

**Purpose**: Represents an analyzed action item transformed into a structured execution plan with actionable steps.

**Storage**: Markdown file in `/Plans/` folder; filename format: `Plan_[timestamp]_[action_item_id].md`

**Schema** (Markdown with YAML frontmatter):

```markdown
---
id: plan_20260214_abc123
action_item_id: gmail_20260214_msg_abc123
priority: high | medium | low
estimated_time: 15
created_at: 2026-02-14T11:31:10Z
completed: false
---

# [Title - clear, actionable verb]

## Summary
[1-2 sentence overview of what needs to be done]

## Steps
- [ ] Step 1 description
- [ ] Step 2 description
- [ ] Step 3 description
...

## Resources
[Resources, contacts, references needed to execute]

## Notes
[Additional context or reminders]
```

**Fields**:
- `id` (string, required): Unique identifier; format: `plan_{timestamp}_{action_item_id}`
  - Example: `plan_20260214_gmail_abc123`
- `action_item_id` (string, required): Reference to parent ActionItem ID (foreign key)
- `priority` (enum: `high` | `medium` | `low`, required): Priority level
- `estimated_time` (integer, required): Estimated minutes to complete
- `created_at` (ISO 8601 datetime, required): When plan was created
- `completed` (boolean, required): Whether all steps are done
- `title` (string, required): Markdown H1 heading; clear action verb (e.g., "Confirm meeting attendance")
- `summary` (string, required): 1-2 sentence overview
- `steps` (array of strings, required): At least 3 items; each formatted as `- [ ] Step description`
- `resources` (string, optional): Links, contact info, or resource requirements
- `notes` (string, optional): Additional context or special instructions

**Validation Rules**:
- All required fields MUST be present
- `id` MUST be unique
- `action_item_id` MUST reference a valid ActionItem (can be checked at creation time or logged if missing)
- `created_at` MUST be valid ISO 8601 format
- `priority` MUST match one of the enum values
- `estimated_time` MUST be a positive integer (minutes)
- `title` MUST be clear and start with action verb (e.g., "Confirm", "Review", "Implement", etc.)
- `steps` MUST have at least 3 items
- Each step MUST be formatted as `- [ ] Description` (Markdown checkbox)
- `completed` is true only if ALL steps are marked as `- [x] Description`

**State Transitions**:
```
Plan States:
┌─────────────┐
│   Created   │  (file written to /Plans/)
└──────┬──────┘
       │ user marks steps as done
       ▼
┌─────────────┐
│   In Progress│  (some steps done, some pending)
└──────┬──────┘
       │ all steps marked [x]
       ▼
┌─────────────┐
│  Completed  │  (move to /Done/; user manually, or auto-detect)
└─────────────┘
```

**Example File**:
```markdown
---
id: plan_20260214_abc123
action_item_id: gmail_20260214_msg_abc123
priority: high
estimated_time: 15
created_at: 2026-02-14T11:31:10Z
completed: false
---

# Confirm meeting attendance for project kickoff

## Summary
Alice is asking for confirmation of attendance at the project kickoff meeting tomorrow at 2 PM EST. Need to check calendar availability and respond.

## Steps
- [ ] Check calendar for conflicts at 2 PM EST tomorrow (Feb 15)
- [ ] Review project kickoff agenda or meeting notes (if available)
- [ ] Reply to Alice confirming attendance or suggesting alternate time
- [ ] Add event to calendar with meeting link and details

## Resources
- Calendar: Outlook / Google Calendar
- Contact: Alice (alice@company.com)
- Meeting link: (will be provided in agenda)

## Notes
This is a high-priority meeting for project initiation. Confirm ASAP to ensure Alice can move forward with planning.
```

---

### 3. Dashboard

**Purpose**: Provides real-time system status and metrics in a single Markdown file that updates automatically.

**Storage**: Single file `Dashboard.md` in vault root

**Schema** (Markdown with metrics):

```markdown
# AI Employee Dashboard

**Status**: Running | Error
**Last Updated**: 2026-02-14T11:35:22Z
**Vault**: /Users/username/Obsidian/MyVault

## System Metrics

- **Pending Action Items**: [N]
- **Completed Plans**: [N]
- **Plans In Progress**: [N]
- **Recent Activity (24h)**: [N] items processed

## Process Health

| Component | Status | Last Run | Errors |
|-----------|--------|----------|--------|
| Watcher | Running | 2026-02-14T11:35:00Z | 0 |
| Plan Generator | Ready | 2026-02-14T11:30:00Z | 0 |

## Recent Activity (Last 24 Hours)

| Time | Action | Status |
|------|--------|--------|
| 2026-02-14T11:31:10 | Processed action item "Meeting reminder" | ✅ |
| 2026-02-14T11:30:45 | Detected new email from alice@company.com | ✅ |
| 2026-02-14T11:15:22 | Dashboard updated | ✅ |

## Alert Log

[Only shows errors/warnings from last 24h; clear if no errors]

- (No alerts in last 24h)

---

**Generated by**: AI Employee Watcher System
**Next Update**: 2026-02-14T12:35:22Z (approx)
```

**Fields**:
- `status` (enum: `Running` | `Error`, required): Overall system status
- `last_updated` (ISO 8601 datetime, required): When dashboard was last refreshed
- `vault` (string, required): Path to Obsidian vault
- `pending_count` (integer, required): Count of files in `/Needs_Action/`
- `completed_count` (integer, required): Count of completed plans (in `/Done/`)
- `in_progress_count` (integer, required): Count of plans with partial checkboxes
- `recent_activity` (array, required): Last 10 actions (each: timestamp, action, status)
- `process_health` (object, required): Status of each component (watcher, plan generator, etc.)

**Validation Rules**:
- `status` MUST be `Running` or `Error`
- `last_updated` MUST be valid ISO 8601 format and recent (within last hour)
- All counts MUST be non-negative integers
- `recent_activity` table MUST have columns: Time, Action, Status
- `process_health` table MUST have columns: Component, Status, Last Run, Errors

**State Transitions**:
```
Dashboard States:
┌──────────────┐
│   Creating   │  (initial generation during vault setup)
└────────┬─────┘
         │
         ▼
┌──────────────┐
│   Running    │  (actively updating as items are processed)
└────────┬─────┘
         │ any component error
         ▼
┌──────────────┐
│    Error     │  (displays in Alert Log; auto-recovers when resolved)
└──────────────┘

Note: Dashboard auto-updates after each watcher run and plan generation.
Transitions happen automatically; no manual state changes.
```

**Example File**:
```markdown
# AI Employee Dashboard

**Status**: Running
**Last Updated**: 2026-02-14T11:35:22Z
**Vault**: /Users/username/Obsidian/MyVault

## System Metrics

- **Pending Action Items**: 3
- **Completed Plans**: 12
- **Plans In Progress**: 2
- **Recent Activity (24h)**: 5 items processed

## Process Health

| Component | Status | Last Run | Errors |
|-----------|--------|----------|--------|
| Gmail Watcher | Running | 2026-02-14T11:35:00Z | 0 |
| Plan Generator | Ready | 2026-02-14T11:31:10Z | 0 |

## Recent Activity (Last 24 Hours)

| Time | Action | Status |
|------|--------|--------|
| 2026-02-14T11:31:10 | Processed action item "Confirm meeting attendance" | ✅ |
| 2026-02-14T11:30:45 | Detected new email from alice@company.com | ✅ |
| 2026-02-14T10:15:22 | Processed action item "Review Q1 roadmap" | ✅ |
| 2026-02-14T10:14:00 | Detected new file "budget_review.txt" | ✅ |
| 2026-02-14T09:00:00 | Dashboard updated | ✅ |

## Alert Log

(No alerts in last 24h)

---

**Generated by**: AI Employee Watcher System
**Next Update**: 2026-02-14T12:35:22Z (approx)
```

---

### 4. Configuration & Company Handbook

**Purpose**: Defines business rules, auto-approval thresholds, and system configuration.

**Storage**: `Company_Handbook.md` in vault root (user-editable)

**Schema** (Markdown):

```markdown
# Company Handbook

## System Configuration

- **Watcher Type**: gmail | filesystem
- **Poll Interval**: 1-5 minutes (default: 5)
- **Vault Path**: [path to Obsidian vault]

## Business Rules

### Auto-Approval Thresholds (for future Silver tier)

**Payments**:
- < $20: Auto-approve if from approved vendor
- $20-$50: Requires manager approval
- > $50: Requires manual approval

**Emails**:
- To known contacts: Auto-approve
- To new contacts: Requires manual approval

**File Operations**:
- Create/read: Auto-allow
- Delete: Requires manual approval

### Priority Levels

- **High**: Must complete same day
- **Medium**: Complete within 2 days
- **Low**: Complete within 1 week

### Contact Directory (Optional)

[User can list known contacts here for email filtering]
```

**Fields**:
- `watcher_type` (string, required): Current watcher type
- `poll_interval` (integer, required): Polling interval in seconds
- `vault_path` (string, required): Path to Obsidian vault
- `auto_approval_thresholds` (object): Future use for HITL workflow
- `priority_definitions` (object): Priority level definitions
- `contact_directory` (object): Known contacts and relationships

**Validation Rules**:
- `watcher_type` MUST be one of: `gmail`, `filesystem`
- `poll_interval` MUST be between 60 and 300 (1-5 minutes)
- `vault_path` MUST be an absolute path that exists
- All fields should be human-readable Markdown (not structured data)

---

### 5. Processed IDs Tracker

**Purpose**: Tracks which items have been processed to prevent duplicates.

**Storage**: JSON file at `/Logs/processed-ids.json`

**Schema** (JSON):

```json
{
  "gmail": {
    "ids": [
      "MessageID1",
      "MessageID2",
      "MessageID3"
    ],
    "last_update": "2026-02-14T11:30:45Z"
  },
  "filesystem": {
    "ids": [
      "file_hash_1",
      "file_hash_2"
    ],
    "last_update": "2026-02-14T11:30:45Z"
  }
}
```

**Fields**:
- `[watcher_type]` (object): One entry per watcher type (gmail, filesystem)
  - `ids` (array of strings): List of processed item IDs (up to 1000 most recent)
  - `last_update` (ISO 8601 datetime): When this list was last modified

**Validation Rules**:
- File MUST be valid JSON
- Each watcher type MUST have `ids` array and `last_update`
- IDs MUST be unique within their watcher type
- ID lists MUST be kept to 1000 most recent items (FIFO cleanup)
- `last_update` MUST be valid ISO 8601 format

---

## Audit Log

**Purpose**: Records all system actions for compliance and debugging.

**Storage**: JSON file at `/Logs/YYYY-MM-DD.json` (one file per day)

**Schema** (JSON Lines format: one JSON object per line):

```json
{"timestamp": "2026-02-14T11:30:45Z", "action_type": "action_item_detected", "source": "gmail", "target": "gmail_20260214_msg_abc123", "parameters": {"from": "alice@company.com", "subject": "Meeting reminder"}, "approval_status": "auto_processed", "result": "success"}
{"timestamp": "2026-02-14T11:31:10Z", "action_type": "plan_created", "source": "process-action-items", "target": "plan_20260214_abc123", "parameters": {"action_item_id": "gmail_20260214_msg_abc123"}, "approval_status": "auto_generated", "result": "success"}
{"timestamp": "2026-02-14T11:35:22Z", "action_type": "dashboard_updated", "source": "dashboard_updater", "target": "Dashboard.md", "parameters": {"pending_count": 3, "completed_count": 12}, "approval_status": "auto", "result": "success"}
```

**Fields**:
- `timestamp` (ISO 8601 datetime): When action occurred
- `action_type` (string): Type of action (action_item_detected, plan_created, error, etc.)
- `source` (string): Component that triggered action
- `target` (string): What was affected (file ID, plan ID, etc.)
- `parameters` (object): Relevant parameters for this action
- `approval_status` (enum): `auto_processed`, `auto_generated`, `manual_approved`, `manual_rejected`
- `result` (enum): `success`, `error`, `retry`, etc.

**Validation Rules**:
- Each line MUST be valid JSON
- `timestamp` MUST be ISO 8601 format
- File MUST be readable as JSON Lines (line-delimited JSON)

---

## Entity Relationships

```
ActionItem (1) ──────→ (1) Plan
     │
     └──→ audit_log (many) entries
              │
              └──→ Stored in /Logs/YYYY-MM-DD.json

Plan (1) ──────→ (1) Dashboard metric
     │
     └──→ audit_log (many) entries

Dashboard (1) ──────→ (many) ActionItems (counts)
     │
     ├──────→ (many) Plans (counts)
     │
     └──→ Company_Handbook (configuration reference)

ProcessedTracker ──────→ ActionItem IDs (deduplication)
```

---

## Summary Table

| Entity | Storage | Format | Lifecycle |
|--------|---------|--------|-----------|
| ActionItem | `/Needs_Action/*.md` | Markdown + YAML | Created → Detected → Processing → Processed → Moved to `/Done/` |
| Plan | `/Plans/*.md` | Markdown + YAML | Created → In Progress → Completed → Moved to `/Done/` |
| Dashboard | `/Dashboard.md` | Markdown | Auto-generated at startup; auto-updated after each action |
| Company_Handbook | `/Company_Handbook.md` | Markdown | Static; user-editable; loaded at startup |
| ProcessedTracker | `/Logs/processed-ids.json` | JSON | Loaded at startup; appended after each item processed; saved at shutdown |
| AuditLog | `/Logs/YYYY-MM-DD.json` | JSON Lines | Appended after each action (one per day) |

---

**Status**: ✅ Phase 1 design complete. Data model fully defined. Ready for Quickstart generation and task list creation.
