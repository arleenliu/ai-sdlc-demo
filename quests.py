#!/usr/bin/env python3
"""
quests — personal state manager and source of truth.

Tracks everything you're doing across all areas of your life:
projects, side quests, reading, writing, ideas, and anything else.
Each item has a status, an area, and an append-only log of updates.
"""

import json
import os
import sys
from datetime import datetime

DATA_FILE = os.path.expanduser("~/.quests.json")

AREAS = ["work", "writing", "learning", "personal", "health", "building"]
STATUSES = ["active", "backlog", "on-hold", "done", "abandoned"]
TYPES = ["project", "quest", "idea", "reading", "note"]


def load():
    if not os.path.exists(DATA_FILE):
        return {"items": [], "next_id": 1}
    with open(DATA_FILE) as f:
        return json.load(f)


def save(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def cmd_add(args):
    if not args:
        die("Usage: quests add <title> [--area <area>] [--type <type>] [--status <status>]")

    title, opts = parse_title_and_flags(args)
    area = opts.get("area", "personal")
    kind = opts.get("type", "quest")
    status = opts.get("status", "active")

    if area not in AREAS:
        die(f"Unknown area '{area}'. Choose from: {', '.join(AREAS)}")
    if kind not in TYPES:
        die(f"Unknown type '{kind}'. Choose from: {', '.join(TYPES)}")
    if status not in STATUSES:
        die(f"Unknown status '{status}'. Choose from: {', '.join(STATUSES)}")

    data = load()
    item = {
        "id": data["next_id"],
        "title": title,
        "area": area,
        "type": kind,
        "status": status,
        "created": now(),
        "updated": now(),
        "log": [],
    }
    data["items"].append(item)
    data["next_id"] += 1
    save(data)
    print(f"[{item['id']}] {item['title']}  ({item['area']} · {item['type']} · {item['status']})")


def cmd_log(args):
    if len(args) < 2:
        die("Usage: quests log <id> <note>")
    item_id = int(args[0])
    note = " ".join(args[1:])

    data = load()
    item = find(data, item_id)
    item["log"].append({"at": now(), "note": note})
    item["updated"] = now()
    save(data)
    print(f"Logged to [{item_id}] {item['title']}")


def cmd_update(args):
    if not args:
        die("Usage: quests update <id> [--status <status>] [--area <area>] [--title <title>]")
    item_id = int(args[0])
    _, opts = parse_title_and_flags(args[1:])

    data = load()
    item = find(data, item_id)

    if "status" in opts:
        if opts["status"] not in STATUSES:
            die(f"Unknown status. Choose from: {', '.join(STATUSES)}")
        item["status"] = opts["status"]
    if "area" in opts:
        if opts["area"] not in AREAS:
            die(f"Unknown area. Choose from: {', '.join(AREAS)}")
        item["area"] = opts["area"]
    if "title" in opts:
        item["title"] = opts["title"]

    item["updated"] = now()
    save(data)
    print(f"Updated [{item_id}] {item['title']}  ({item['area']} · {item['type']} · {item['status']})")


def cmd_show(args):
    if not args:
        die("Usage: quests show <id>")
    item_id = int(args[0])
    data = load()
    item = find(data, item_id)

    print(f"\n[{item['id']}] {item['title']}")
    print(f"    area:    {item['area']}")
    print(f"    type:    {item['type']}")
    print(f"    status:  {item['status']}")
    print(f"    created: {item['created']}")
    print(f"    updated: {item['updated']}")
    if item["log"]:
        print("\n    log:")
        for entry in item["log"]:
            print(f"      {entry['at']}  {entry['note']}")
    print()


def cmd_list(args):
    _, opts = parse_title_and_flags(args)
    data = load()
    items = data["items"]

    if "area" in opts:
        items = [i for i in items if i["area"] == opts["area"]]
    if "status" in opts:
        items = [i for i in items if i["status"] == opts["status"]]
    if "type" in opts:
        items = [i for i in items if i["type"] == opts["type"]]

    if not items:
        print("Nothing found.")
        return

    by_area = {}
    for item in items:
        by_area.setdefault(item["area"], []).append(item)

    for area, group in sorted(by_area.items()):
        print(f"\n  {area.upper()}")
        for item in group:
            marker = status_marker(item["status"])
            log_count = f"  ({len(item['log'])} updates)" if item["log"] else ""
            print(f"    {marker} [{item['id']}] {item['title']}  · {item['type']}{log_count}")
    print()


def cmd_search(args):
    if not args:
        die("Usage: quests search <query>")
    query = " ".join(args).lower()
    data = load()
    results = []
    for item in data["items"]:
        if query in item["title"].lower():
            results.append((item, None))
            continue
        for entry in item["log"]:
            if query in entry["note"].lower():
                results.append((item, entry))
                break

    if not results:
        print("No results.")
        return

    for item, matched_entry in results:
        marker = status_marker(item["status"])
        print(f"  {marker} [{item['id']}] {item['title']}  ({item['area']} · {item['status']})")
        if matched_entry:
            print(f"       └ {matched_entry['at']}  {matched_entry['note']}")


# --- helpers ---

def find(data, item_id):
    for item in data["items"]:
        if item["id"] == item_id:
            return item
    die(f"Item #{item_id} not found")


def status_marker(status):
    return {
        "active":    "▶",
        "backlog":   "○",
        "on-hold":   "⏸",
        "done":      "✓",
        "abandoned": "✗",
    }.get(status, "?")


def parse_title_and_flags(args):
    title_parts = []
    opts = {}
    i = 0
    while i < len(args):
        if args[i].startswith("--") and i + 1 < len(args):
            opts[args[i][2:]] = args[i + 1]
            i += 2
        else:
            title_parts.append(args[i])
            i += 1
    return " ".join(title_parts), opts


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(1)


COMMANDS = {
    "add": cmd_add,
    "log": cmd_log,
    "update": cmd_update,
    "show": cmd_show,
    "list": cmd_list,
    "search": cmd_search,
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print("quests — personal state manager\n")
        print("Commands:")
        print("  add <title> [--area <area>] [--type <type>] [--status <status>]")
        print("  log <id> <note>")
        print("  update <id> [--status <s>] [--area <a>] [--title <t>]")
        print("  show <id>")
        print("  list [--area <a>] [--status <s>] [--type <t>]")
        print("  search <query>")
        print(f"\nAreas:    {', '.join(AREAS)}")
        print(f"Statuses: {', '.join(STATUSES)}")
        print(f"Types:    {', '.join(TYPES)}")
        sys.exit(0)

    COMMANDS[sys.argv[1]](sys.argv[2:])
