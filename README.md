# AI Employee: Bronze Tier Personal AI Assistant

Automatically detect action items from external sources (Gmail or filesystem), create structured execution plans using Claude Code, and manage them in an Obsidian vault.

## Quick Start

For detailed setup instructions, see [Quickstart Guide](./specs/001-vault-watcher-system/quickstart.md).

### Installation

```bash
# 1. Clone repository
git clone <repo-url>
cd ai-employee

# 2. Create Python virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your settings (vault path, watcher type, etc.)

# 5. Initialize vault structure
python src/cli.py init
```

### Running the Watcher

```bash
# Start watching for new items
python src/cli.py watch

# Or run once and exit
python src/cli.py watch-once

# Process detected action items into plans
python src/cli.py process

# Update dashboard
python src/cli.py update-dashboard
```

## Features

- **Filesystem Watcher**: Monitor a directory for new .txt and .md files
- **Gmail Watcher**: Automatically fetch unread emails (OAuth 2.0)
- **Plan Generation**: Convert action items to structured plans using Claude Code Agent Skills
- **Dashboard**: Real-time system status and activity tracking in Dashboard.md
- **Vault Storage**: All data stored locally in Obsidian vault
- **Duplicate Prevention**: Automatic deduplication of processed items

## Architecture

- **Language**: Python 3.13+
- **Core Libraries**: watchdog, google-api-python-client, python-dotenv, pyyaml
- **Vault**: Obsidian v1.10.6+ (local Markdown files)
- **AI**: Claude Code Agent Skills for plan generation

## Documentation

- [Specification](./specs/001-vault-watcher-system/spec.md) - Feature requirements and acceptance criteria
- [Architecture Plan](./specs/001-vault-watcher-system/plan.md) - Technical design and decisions
- [Data Model](./specs/001-vault-watcher-system/data-model.md) - Entity schemas and relationships
- [Quickstart](./specs/001-vault-watcher-system/quickstart.md) - Step-by-step setup guide
- [Tasks](./specs/001-vault-watcher-system/tasks.md) - Implementation task list

## Bronze Tier Scope

This is a Bronze tier implementation focusing on core functionality:
- Read-only vault operations (no external actions)
- Single watcher (Gmail OR filesystem)
- Manual testing (no automated test suite)
- Local-first architecture (all data in vault)

## Environment Variables

See `.env.example` for all configuration options. Key variables:
- `OBSIDIAN_VAULT_PATH`: Path to your Obsidian vault (required)
- `WATCHER_TYPE`: `gmail` or `filesystem` (required)
- `WATCH_DIRECTORY`: Directory to monitor (filesystem watcher only)
- `WATCHER_POLL_INTERVAL`: Polling interval in seconds (1-300, default 300)

## Troubleshooting

See [Quickstart Guide - Troubleshooting](./specs/001-vault-watcher-system/quickstart.md#troubleshooting) section for common issues and solutions.

## Next Steps

1. Install dependencies: `pip install -r requirements.txt`
2. Configure `.env` file
3. Run initialization: `python src/cli.py init`
4. Start watcher: `python src/cli.py watch`
5. View manual testing guide: `tests/manual_tests.md`

## License

MIT

---

**Status**: Bronze Tier MVP - Ready for testing
**Last Updated**: 2026-02-14
