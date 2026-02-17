# Research & Technical Decisions: Vault Watcher System

**Feature**: 001-vault-watcher-system | **Date**: 2026-02-14

This document captures the technical research and decisions made during Phase 0 planning. Each decision is based on requirements and best practices for the Bronze tier implementation.

## RQ-001: Watcher Pattern Implementation

### Decision
Use `watchdog>=4.0.0` library with custom `BaseWatcher` abstract class adapter pattern.

### Rationale
- **watchdog** is the standard Python file system monitoring library; actively maintained and widely used
- Supports cross-platform (Windows, macOS, Linux) event-based monitoring (not polling)
- Lightweight and efficient; minimal CPU overhead
- Easily extensible via Observer pattern for custom handlers
- Abstract BaseWatcher class provides consistent interface for Gmail and filesystem watchers

### Alternatives Considered
1. **Polling-based approach** (scan directory every N seconds)
   - Rejected: Less efficient, higher CPU usage, harder to detect rapid changes
2. **Operating system-specific APIs** (inotify on Linux, FSEvents on macOS, etc.)
   - Rejected: Too much platform-specific code; watchdog abstracts this
3. **Custom watch daemon**
   - Rejected: Duplicates watchdog functionality; unnecessary complexity

### Implementation Pattern

```python
from abc import ABC, abstractmethod
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class BaseWatcher(ABC):
    """Abstract base class for all watchers."""

    @abstractmethod
    def check_for_updates(self) -> List[ActionItem]:
        """Check external source for new items. Return list of new ActionItems."""
        pass

    @abstractmethod
    def create_action_file(self, item: ActionItem) -> None:
        """Create action file in /Needs_Action/ for the item."""
        pass

    def run(self):
        """Main watcher loop. Load processed IDs, detect updates, handle errors."""
        try:
            processed_ids = ProcessedTracker.load()
            items = self.check_for_updates()
            for item in items:
                if item.id not in processed_ids:
                    self.create_action_file(item)
                    processed_ids.add(item.id)
            ProcessedTracker.save(processed_ids)
        except Exception as e:
            logger.error(f"Watcher error: {e}")
            # Exponential backoff retry logic handled by caller
```

### Key Implementation Points
- **Inheritance hierarchy**: BaseWatcher (abstract) ← FilesystemWatcher, GmailWatcher
- **Processed ID tracking**: JSON file per watcher type at `/Logs/processed-ids.json`
- **Error handling**: Catch exceptions; log to `/Logs/`; return gracefully (no crashes)
- **Configuration**: Read from environment variables (OBSIDIAN_VAULT_PATH, WATCH_DIRECTORY, etc.)

---

## RQ-002: Gmail API Integration

### Decision
Use OAuth 2.0 desktop app flow with `google-api-python-client>=2.100.0` and `google-auth-oauthlib>=1.0.0`.

### Rationale
- **OAuth 2.0 desktop app flow** is the recommended approach for personal/local applications
- User grants permission once; refresh token is long-lived (can be stored securely)
- `google-auth-oauthlib` handles the OAuth flow; no need to implement from scratch
- Separates user credentials from API key (better security posture)
- Compatible with Gmail API (v1)

### Alternatives Considered
1. **Service Account** (not suitable for personal email)
   - Rejected: Service accounts are for server-to-server auth; not for user's personal Gmail
2. **Less secure app passwords** (deprecated by Google)
   - Rejected: Google deprecated this; OAuth 2.0 is the official path
3. **API key only** (read-only)
   - Rejected: Insufficient permissions; need to access user's inbox

### Implementation Pattern

```python
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

class GmailWatcher(BaseWatcher):
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

    def authenticate(self):
        """Perform OAuth 2.0 desktop app flow. Return Credentials object."""
        flow = InstalledAppFlow.from_client_secrets_file(
            'client_secret.json',  # Download from Google Cloud Console
            scopes=self.SCOPES
        )
        creds = flow.run_local_server(port=0)  # Opens browser for user consent
        # Save refresh token to environment variable (careful: never commit!)
        return creds

    def check_for_updates(self) -> List[ActionItem]:
        """Fetch unread emails from Gmail inbox."""
        service = build('gmail', 'v1', credentials=self.creds)
        results = service.users().messages().list(
            userId='me',
            q='is:unread',  # Only unread emails
            maxResults=10
        ).execute()

        items = []
        for msg in results.get('messages', []):
            email_data = service.users().messages().get(
                userId='me',
                id=msg['id']
            ).execute()
            action_item = ActionItem.from_email(email_data)
            items.append(action_item)
        return items
```

### Key Implementation Points
- **Token storage**: Refresh token stored in `GMAIL_REFRESH_TOKEN` env var
- **Scopes**: Use minimal scopes (`gmail.readonly` only; no send/modify)
- **Rate limiting**: Gmail API limit is 250 req/min; no issue for 5-min polling interval
- **Polling interval**: Minimum 1 minute, maximum 5 minutes (configurable)
- **Error handling**: Network errors trigger exponential backoff; auth errors halt and alert

### Setup Requirements
1. User must create Google Cloud project and enable Gmail API
2. User must download OAuth 2.0 credentials file (client_secret.json)
3. First run: Browser opens for user consent; token is generated
4. Token stored securely in `.env` (gitignored)

---

## RQ-003: Filesystem Monitoring Best Practices

### Decision
Use `watchdog` event-based monitoring for filesystem watcher. File naming: `[source]_[timestamp]_[id].md`. Markdown frontmatter for metadata.

### Rationale
- **Event-based monitoring** is more efficient than polling; detects changes instantly
- **Markdown frontmatter** (YAML front matter in `.md` files) is standard in Obsidian and allows metadata storage
- **Naming convention** (`[source]_[timestamp]_[id].md`) ensures unique filenames and sorts chronologically
- **Metadata in frontmatter** separates structure from content; easy to parse

### Alternatives Considered
1. **JSON storage** instead of Markdown
   - Rejected: Obsidian is Markdown-first; JSON doesn't render nicely in vault
2. **Polling-based detection**
   - Rejected: Inefficient; watchdog events are better
3. **Storing metadata in filename only**
   - Rejected: Limits information; frontmatter is more structured

### File Format Example

**Action Item** (in `/Needs_Action/gmail_2026-02-14T11-30-45_abc123.md`):
```markdown
---
id: abc123
source: gmail
from: user@example.com
timestamp: 2026-02-14T11:30:45Z
processed: false
---

# Meeting reminder from Alice

Alice sent you a reminder about tomorrow's 2 PM sync.

Please confirm your availability.
```

**Plan** (in `/Plans/Plan_2026-02-14T11-31-10_abc123.md`):
```markdown
---
id: plan_abc123
action_item_id: abc123
priority: medium
estimated_time: 15
created_at: 2026-02-14T11:31:10Z
---

# Confirm meeting availability for 2 PM sync

## Summary
Alice requested confirmation for tomorrow's 2 PM sync meeting.

## Steps
- [ ] Check calendar for 2 PM slot tomorrow
- [ ] Reply to Alice confirming or suggesting alternative time
- [ ] Add event to calendar

## Resources
- Calendar app (configured)
- Contact: Alice (alice@example.com)
```

### Key Implementation Points
- **Frontmatter parsing**: Use `python-frontmatter>=1.0.0` or `pyyaml>=6.0.0`
- **File watching**: Use `watchdog.Observer` with custom `FileSystemEventHandler`
- **Watch directory**: Read from env var `WATCH_DIRECTORY`
- **Supported files**: Monitor `.md` and `.txt` files only (ignore others)
- **Duplicate detection**: Hash file content; compare to processed IDs

---

## RQ-004: Environment Configuration

### Decision
Use `python-dotenv>=1.0.0` to load environment variables from `.env` file (gitignored). Provide `.env.example` (committed) with all required variables.

### Rationale
- **python-dotenv** is standard for managing local configuration in Python
- **`.env` file** (gitignored) keeps secrets out of repository
- **`.env.example`** (committed) documents required configuration without exposing secrets
- **Environment variables** are compatible with all platforms and process managers

### Configuration Variables

```bash
# .env (gitignored)
OBSIDIAN_VAULT_PATH=/Users/username/Obsidian/MyVault
WATCHER_TYPE=gmail  # or "filesystem"
WATCH_DIRECTORY=/Users/username/Downloads  # Used only if WATCHER_TYPE=filesystem
WATCHER_POLL_INTERVAL=300  # 5 minutes (in seconds)
DRY_RUN=false
DEV_MODE=false

# Gmail-specific (if WATCHER_TYPE=gmail)
GMAIL_REFRESH_TOKEN=refresh_token_from_oauth_flow

# Logging
LOG_LEVEL=INFO
LOG_FILE=/Logs/YYYY-MM-DD.json
```

```bash
# .env.example (committed - no secrets)
OBSIDIAN_VAULT_PATH=/path/to/obsidian/vault
WATCHER_TYPE=gmail  # Options: gmail, filesystem
WATCH_DIRECTORY=/path/to/watch/directory  # Used only if WATCHER_TYPE=filesystem
WATCHER_POLL_INTERVAL=300  # Seconds (1-300 recommended)
DRY_RUN=false
DEV_MODE=false
# GMAIL_REFRESH_TOKEN=<populate after oauth flow>
LOG_LEVEL=INFO
```

### Key Implementation Points
- Load `.env` at startup using `python-dotenv.load_dotenv()`
- Validate all required variables present; error if missing
- Support environment variable overrides (for CI/CD, containers)
- Document each variable in `.env.example`

---

## RQ-005: Duplicate Prevention

### Decision
Track processed item IDs in JSON file at `/Logs/processed-ids.json`. One JSON file per watcher type. ID uniqueness depends on source (Gmail: message ID; filesystem: file hash).

### Rationale
- **File-based tracking** is persistent; survives process restarts
- **JSON format** is human-readable and easy to inspect for debugging
- **Per-watcher tracking** allows independent watcher scaling
- **ID uniqueness** varies by source; Gmail message IDs are unique; filesystem file hashes detect content duplicates

### File Format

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
      "hash_of_file1",
      "hash_of_file2"
    ],
    "last_update": "2026-02-14T11:30:45Z"
  }
}
```

### Key Implementation Points
- **Load on startup**: Read `/Logs/processed-ids.json`; initialize if missing
- **Add after processing**: Add ID to appropriate watcher list
- **Save atomically**: Write to temp file, then rename (avoid corruption)
- **Cleanup policy**: Keep last 1000 IDs per watcher (FIFO); older IDs discarded
- **Error handling**: If file corrupted, log warning and reinitialize

### Python Implementation

```python
class ProcessedTracker:
    @staticmethod
    def load() -> dict:
        """Load processed IDs from JSON file."""
        if not os.path.exists(PROCESSED_IDS_FILE):
            return {"gmail": {"ids": []}, "filesystem": {"ids": []}}
        with open(PROCESSED_IDS_FILE, 'r') as f:
            return json.load(f)

    @staticmethod
    def has(watcher_type: str, item_id: str) -> bool:
        """Check if item ID has been processed."""
        data = ProcessedTracker.load()
        return item_id in data.get(watcher_type, {}).get("ids", [])

    @staticmethod
    def add(watcher_type: str, item_id: str) -> None:
        """Mark item ID as processed."""
        data = ProcessedTracker.load()
        if watcher_type not in data:
            data[watcher_type] = {"ids": []}
        data[watcher_type]["ids"].append(item_id)
        # Keep only last 1000 IDs
        data[watcher_type]["ids"] = data[watcher_type]["ids"][-1000:]
        data[watcher_type]["last_update"] = datetime.utcnow().isoformat()
        ProcessedTracker.save(data)

    @staticmethod
    def save(data: dict) -> None:
        """Save processed IDs to JSON file (atomic write)."""
        temp_file = PROCESSED_IDS_FILE + '.tmp'
        with open(temp_file, 'w') as f:
            json.dump(data, f, indent=2)
        os.replace(temp_file, PROCESSED_IDS_FILE)
```

---

## RQ-006: Agent Skill Integration

### Decision
Call `process-action-items` Agent Skill from Python via Claude Code API. Skill located at `.claude/skills/process-action-items/`. Skill input: ActionItem Markdown content. Skill output: Plan Markdown content.

### Rationale
- **Agent Skills encapsulate Claude Code logic** (per Constitution Principle III)
- **Separation of concerns**: Python handles I/O and state; Claude Code handles reasoning
- **Reusability**: Skill can be called from multiple sources (CLI, other scripts, etc.)
- **Versioning**: Skill can be updated independently of Python code

### Skill Structure

Expected at `.claude/skills/process-action-items/`:
```
.claude/skills/process-action-items/
├── manifest.json         # Skill metadata
└── prompt.md            # Skill prompt template
```

### Invocation Pattern

```python
class AgentSkillClient:
    """Client for calling Claude Code Agent Skills."""

    @staticmethod
    def process_action_item(action_item_content: str) -> str:
        """
        Call process-action-items skill to create plan from action item.

        Args:
            action_item_content: Full Markdown content of action item

        Returns:
            Plan Markdown content (with frontmatter)

        Raises:
            SkillError: If skill invocation fails
        """
        # This is a placeholder; actual implementation depends on
        # how Claude Code Agent Skills are invoked from Python.
        # Options:
        # 1. HTTP API call to Claude Code service
        # 2. Subprocess call to Claude Code CLI
        # 3. Direct Python import of skill prompt

        # For Bronze tier, we'll use a simple approach:
        # Create a temporary prompt file with action item content,
        # then run Claude Code to process it.

        skill_prompt = f"""
You are the process-action-items skill. Your job is to analyze an action item
and create a structured execution plan.

## Action Item

{action_item_content}

## Your Task

Analyze the action item above and create a structured plan with:
1. Title (clear, actionable)
2. Summary (1-2 sentences)
3. Steps (numbered list, at least 3 items, each as a checkbox)
4. Resource requirements (if any)
5. Priority (high/medium/low)
6. Estimated time (minutes)

Output the plan as a Markdown file with YAML frontmatter (see template below).

## Output Format

---
id: plan_{{ generate_unique_id }}
action_item_id: {{ extract_from_action_item }}
priority: {{ high|medium|low }}
estimated_time: {{ minutes }}
created_at: {{ now_iso8601 }}
---

# [Title]

## Summary
[1-2 sentences]

## Steps
- [ ] Step 1
- [ ] Step 2
- [ ] Step 3
...

## Resources
[Required resources or references]
"""

        # TODO: Implement actual skill invocation
        # For now, return placeholder
        return "Plan content from skill"
```

### Key Implementation Points
- **Error handling**: Skill invocation can fail (API errors, timeout, invalid response)
- **Fallback**: If skill fails, create stub Plan with error message; log to `/Logs/`
- **Timeout**: Set 30-second timeout for skill invocation (to meet SC-003 latency)
- **Retry**: Don't retry skill failures (they're usually logic errors, not transient)

### Integration Point
- **Caller**: `DashboardUpdater.process_action_item()` or main CLI loop
- **Input**: ActionItem file content (Markdown with frontmatter)
- **Output**: Plan Markdown content (to be written to `/Plans/`)

---

## Summary: Technical Stack for Bronze Tier

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| Runtime | Python | 3.13+ | Watcher scripts |
| Filesystem Monitoring | watchdog | 4.0.0+ | Event-based file system monitoring |
| Gmail Integration | google-api-python-client | 2.100.0+ | Gmail API client |
| OAuth 2.0 | google-auth-oauthlib | 1.0.0+ | OAuth flow for Gmail |
| Configuration | python-dotenv | 1.0.0+ | Environment variable management |
| Markdown Parsing | pyyaml | 6.0.0+ | YAML frontmatter parsing |
| Logging | Python logging (stdlib) | Built-in | Structured JSON logging |
| Testing | pytest | 7.0.0+ | (Optional for Bronze; recommended for Silver) |
| Vault Storage | Local Markdown files | N/A | Obsidian vault (user-managed) |
| Agent Skill Call | Claude Code API | TBD | Process action items → create plans |

---

## Next Steps

1. **Phase 1 Design**: Generate `data-model.md` with entity schemas and state transitions
2. **Phase 1 Design**: Generate `quickstart.md` with 7-step setup guide
3. **Phase 1 Design**: Update `.claude/skills/process-action-items/` integration documentation
4. **Phase 2**: Begin implementation with Phase 0 (vault initialization)

---

**Status**: ✅ Phase 0 research complete. All technical decisions made. Ready for Phase 1 design.
