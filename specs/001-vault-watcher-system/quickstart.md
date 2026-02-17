# Quickstart Guide: Vault Watcher System

**Feature**: 001-vault-watcher-system | **Date**: 2026-02-14 | **Tier**: Bronze

This guide walks you through setting up the Bronze tier Personal AI Employee vault watcher system in 7 steps.

## Prerequisites

Before starting, ensure you have:
- **Python 3.13+** installed (check: `python --version`)
- **Obsidian v1.10.6+** installed with a vault already created
- **pip** package manager (comes with Python)
- **Git** for version control (optional but recommended)
- **Internet connection** (for Gmail API setup)

### For Gmail Watcher (Optional)

If you choose the Gmail watcher instead of filesystem:
- Google account with Gmail enabled
- Access to create a Google Cloud project
- Ability to set up OAuth 2.0 credentials

---

## Step 1: Clone or Initialize Repository

```bash
# Clone the repository (if not already done)
git clone <repo-url> ai-employee
cd ai-employee

# Or if already in the repository
cd ~/path/to/ai-employee
```

---

## Step 2: Create Python Virtual Environment

Create an isolated Python environment for this project:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# You should see (venv) in your terminal prompt
```

---

## Step 3: Install Dependencies

Install required Python packages:

```bash
# Install from requirements.txt
pip install -r requirements.txt

# Or install individually:
pip install watchdog>=4.0.0
pip install google-api-python-client>=2.100.0
pip install google-auth-oauthlib>=1.0.0
pip install python-dotenv>=1.0.0
pip install pyyaml>=6.0.0
```

**Expected output**: All packages installed successfully without errors.

---

## Step 4: Configure Environment Variables

Create a `.env` file in the repository root with your configuration:

```bash
# Copy the template
cp .env.example .env

# Edit .env with your settings
# On macOS/Linux:
nano .env
# On Windows:
notepad .env
```

### Example .env Configuration

```bash
# Obsidian vault path (REQUIRED)
OBSIDIAN_VAULT_PATH=/Users/username/Obsidian/MyVault

# Watcher type (REQUIRED)
# Options: "gmail" or "filesystem"
WATCHER_TYPE=filesystem

# For filesystem watcher (required if WATCHER_TYPE=filesystem)
WATCH_DIRECTORY=/Users/username/Downloads

# For Gmail watcher (required if WATCHER_TYPE=gmail)
# GMAIL_REFRESH_TOKEN=<will be generated after OAuth flow>

# Watcher polling interval in seconds (optional)
# Default: 300 (5 minutes)
# Valid range: 60 to 300
WATCHER_POLL_INTERVAL=300

# Development/debug flags
DRY_RUN=false
DEV_MODE=false

# Logging
LOG_LEVEL=INFO
```

**Important**:
- Never commit `.env` to Git (it contains secrets)
- Keep `.env` in your `.gitignore` (it should already be)
- `.env.example` should have placeholders (committed for documentation)

---

## Step 5: Initialize Vault Structure

Run the initialization script to create the required vault folder structure:

```bash
# Run initialization
python src/cli.py init

# This creates:
# - /Needs_Action/ (for incoming action items)
# - /Plans/ (for generated plans)
# - /Done/ (for completed items)
# - /Logs/ (for system logs)
# - /Pending_Approval/ (for sensitive actions - future use)
# - /Approved/ (for approved items - future use)
# - /Rejected/ (for rejected items - future use)
# - /Inbox/ (for user inbox - future use)
# - Dashboard.md (system status dashboard)
# - Company_Handbook.md (business rules - user editable)
```

**Verification**:
- Open your Obsidian vault in Obsidian app
- Confirm all 8 folders are visible
- Confirm `Dashboard.md` and `Company_Handbook.md` exist

---

## Step 6: Set Up Gmail Watcher (Optional)

Skip this step if you chose **filesystem watcher**. Do this step only if you chose **gmail watcher**.

### 6a. Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project (name it "AI Employee" or similar)
3. Enable the Gmail API:
   - Search for "Gmail API"
   - Click "Enable"
4. Create OAuth 2.0 credentials:
   - Go to Credentials → Create Credentials → OAuth 2.0 Desktop App
   - Download the JSON credentials file
   - Save it as `client_secret.json` in the repository root

### 6b. Run OAuth Flow

```bash
# Run authentication (first time only)
python src/cli.py auth-gmail

# This will:
# 1. Open your browser
# 2. Ask you to sign in to Gmail
# 3. Ask for permission to read your inbox
# 4. Generate a refresh token
# 5. Save the token to GMAIL_REFRESH_TOKEN in .env automatically

# Verify token was saved:
grep GMAIL_REFRESH_TOKEN .env
```

**Verification**:
- Check `.env` file; `GMAIL_REFRESH_TOKEN` should be populated
- You should see a message: "✅ Gmail authentication successful"

---

## Step 7: Verify Setup

Run the verification script to confirm everything is working:

```bash
# Run verification
python src/cli.py verify

# This checks:
# - Obsidian vault path exists
# - All 8 required folders exist
# - Dashboard.md is readable
# - Environment variables are set
# - Watcher can connect (Gmail or filesystem)
# - Logs directory is writable

# Expected output:
# ✅ Vault path exists: /Users/username/Obsidian/MyVault
# ✅ Folder /Needs_Action exists
# ✅ Folder /Plans exists
# ✅ Folder /Done exists
# ✅ ... (8 total)
# ✅ Dashboard.md is readable
# ✅ Watcher type: filesystem
# ✅ Watch directory: /Users/username/Downloads
# ✅ Logs directory is writable
# ✅ All checks passed! Ready to run watcher.
```

---

## Running the Watcher

Once setup is complete, you can run the watcher:

```bash
# Run watcher (polls for new items)
python src/cli.py watch

# This will:
# 1. Load configuration from .env
# 2. Check for new items (Gmail inbox or filesystem directory)
# 3. Create ActionItem files in /Needs_Action/ for new items
# 4. Update Dashboard.md with metrics
# 5. Poll periodically (default: every 5 minutes)
# 6. Log all activity to /Logs/YYYY-MM-DD.json

# To stop: Press Ctrl+C
```

### Manual Testing Flow

After starting the watcher, test the complete flow:

1. **Add a test item** (depending on your watcher type):
   - **Filesystem watcher**: Create a new file in your `WATCH_DIRECTORY` (e.g., `test.txt`)
   - **Gmail watcher**: Send yourself an email and mark it as unread

2. **Wait for watcher to detect it**:
   - Watcher polls every 5 minutes (or your configured interval)
   - Alternatively, manually trigger: `python src/cli.py watch-once`

3. **Verify action item was created**:
   - Check your vault in Obsidian
   - Look in `/Needs_Action/` folder
   - Confirm a new `.md` file was created with your test item's title

4. **Verify plan was created**:
   - Claude Code will automatically process the action item
   - Check `/Plans/` folder for a new plan file
   - Confirm it has the structure: title, summary, steps (with checkboxes), resources

5. **Verify dashboard updated**:
   - Open `Dashboard.md` in Obsidian
   - Confirm "Pending Action Items" count is correct
   - Confirm recent activity shows your test item

6. **Verify logs**:
   - Check `/Logs/` folder
   - Open `YYYY-MM-DD.json` (today's date)
   - Confirm JSON log entries for each action

---

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OBSIDIAN_VAULT_PATH` | Yes | - | Absolute path to your Obsidian vault |
| `WATCHER_TYPE` | Yes | - | `gmail` or `filesystem` |
| `WATCH_DIRECTORY` | If filesystem | - | Directory to monitor (filesystem watcher only) |
| `WATCHER_POLL_INTERVAL` | No | 300 | Polling interval in seconds (60-300) |
| `GMAIL_REFRESH_TOKEN` | If Gmail | - | OAuth 2.0 refresh token (set automatically) |
| `DRY_RUN` | No | false | If `true`, logs actions without executing |
| `DEV_MODE` | No | false | If `true`, uses test data only |
| `LOG_LEVEL` | No | INFO | Logging level: DEBUG, INFO, WARNING, ERROR |

---

## Troubleshooting

### Q: "Obsidian vault not found" error

**A**: Check that `OBSIDIAN_VAULT_PATH` in `.env` is correct and the path exists:
```bash
# Verify path exists
ls -la /path/to/vault

# Update .env if needed
nano .env
```

### Q: "Python 3.13 required" error

**A**: Check Python version and upgrade if needed:
```bash
python --version
# If < 3.13, install Python 3.13+ from python.org
```

### Q: Gmail watcher not detecting emails

**A**: Check Gmail OAuth setup:
```bash
# Verify token is set
grep GMAIL_REFRESH_TOKEN .env

# If empty, rerun auth:
python src/cli.py auth-gmail

# Check Gmail API is enabled in Google Cloud Console
```

### Q: Watcher not detecting new files

**A**: Check filesystem watcher configuration:
```bash
# Verify watch directory exists
ls -la /path/to/watch

# Check for files
ls /path/to/watch

# Update .env if directory is wrong
WATCH_DIRECTORY=/correct/path
```

### Q: "No module named 'watchdog'" error

**A**: Install dependencies:
```bash
pip install -r requirements.txt
```

### Q: Action items not moving to `/Done/`

**A**: This is normal - only happens when plans are marked complete in Obsidian. You must manually check off all steps in the plan, then the system will move it.

### Q: Dashboard not updating

**A**: Dashboard updates after each watcher run. If it's stale:
```bash
# Force manual update
python src/cli.py update-dashboard

# Or wait for next watcher poll cycle
```

### Q: Errors in logs

**A**: Check log files for details:
```bash
# View today's log
cat /path/to/vault/Logs/$(date +%Y-%m-%d).json | jq '.'

# Or tail the most recent entries
tail -f /path/to/vault/Logs/$(date +%Y-%m-%d).json
```

---

## Next Steps

1. **Run the watcher**: `python src/cli.py watch`
2. **Test with a real item**: Add an email or file; wait for watcher to detect it
3. **Review generated plans**: Check `/Plans/` folder for plan structure
4. **Customize Company Handbook**: Edit `/Company_Handbook.md` with your business rules
5. **Set up automation** (optional): Use cron (macOS/Linux) or Task Scheduler (Windows) to run watcher periodically

---

## Documentation

For more details, see:
- `spec.md` - Feature specification and requirements
- `plan.md` - Implementation architecture and design decisions
- `data-model.md` - Data entity schemas and relationships
- `research.md` - Technical research and technology choices

---

## Support

For issues or questions:
1. Check the **Troubleshooting** section above
2. Review log files in `/Logs/` for error details
3. Check console output for error messages
4. See `README.md` for additional documentation

---

**Status**: ✅ Setup complete. You're ready to run the vault watcher system!

**Next command**: `python src/cli.py watch`
