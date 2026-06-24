# quests

A personal state manager and source of truth for everything you're working on.

Not a task list. A living record of your active projects, side quests, ideas, reading, and anything else competing for your attention — with a log of where each thing actually stands.

## Concepts

| Field | Options |
|-------|---------|
| **area** | `work`, `writing`, `learning`, `personal`, `health`, `building` |
| **type** | `project`, `quest`, `idea`, `reading`, `note` |
| **status** | `active`, `backlog`, `on-hold`, `done`, `abandoned` |

Each item has an append-only **log** — timestamped notes that build a history of how something evolved.

## Usage

```bash
# Add something you're working on
python quests.py add "Learn tmux" --area learning --type quest

# Add an update
python quests.py log 1 "Got through pane splitting, next: sessions"

# See everything active
python quests.py list --status active

# See everything in a given area
python quests.py list --area writing

# Full detail on one item
python quests.py show 1

# Move something to backlog
python quests.py update 1 --status backlog

# Search across titles and log entries
python quests.py search "tmux"
```

## Status markers

| Marker | Status |
|--------|--------|
| ▶ | active |
| ○ | backlog |
| ⏸ | on-hold |
| ✓ | done |
| ✗ | abandoned |

## Data

Stored in `~/.quests.json` — one file, stays out of any project directory.
