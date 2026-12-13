#!/usr/bin/env python3
"""Register the ELI5 plugin in this computer's Claude Code user settings.

Adds the BiGbIgBBBB/ELI5 marketplace (with auto-update on) and enables the
eli5 plugin in ~/.claude/settings.json, keeping every other setting. Claude
Code installs the plugin at its next start and updates it from GitHub after.

Works on macOS, Linux and Windows. Run it from a clone, or without one:

    curl -fsSL https://raw.githubusercontent.com/BiGbIgBBBB/ELI5/main/scripts/setup-claude-settings.py | python3 -

Pass --remove to undo.
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

MARKETPLACE = "eli5-marketplace"
PLUGIN = "eli5@" + MARKETPLACE
REPO = "BiGbIgBBBB/ELI5"


def settings_path() -> Path:
    base = os.environ.get("CLAUDE_CONFIG_DIR")
    return (Path(base).expanduser() if base else Path.home() / ".claude") / "settings.json"


def main() -> int:
    remove = "--remove" in sys.argv[1:]
    path = settings_path()

    settings = {}
    if path.exists():
        text = path.read_text(encoding="utf-8")
        if text.strip():
            try:
                settings = json.loads(text)
            except json.JSONDecodeError as e:
                print(f"error: {path} is not valid JSON ({e}); fix it first, nothing was changed.", file=sys.stderr)
                return 1
        if not isinstance(settings, dict):
            print(f"error: {path} does not hold a JSON object; nothing was changed.", file=sys.stderr)
            return 1

    markets = settings.setdefault("extraKnownMarketplaces", {})
    enabled = settings.setdefault("enabledPlugins", {})

    if remove:
        markets.pop(MARKETPLACE, None)
        enabled.pop(PLUGIN, None)
        for key in ("extraKnownMarketplaces", "enabledPlugins"):
            if not settings[key]:
                del settings[key]
    else:
        markets[MARKETPLACE] = {
            "source": {"source": "github", "repo": REPO},
            "autoUpdate": True,
        }
        enabled[PLUGIN] = True

    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        stamp, n = time.strftime("%Y%m%d%H%M%S"), 0
        backup = path.with_name(f"settings.json.bak.{stamp}")
        while backup.exists():
            n += 1
            backup = path.with_name(f"settings.json.bak.{stamp}-{n}")
        shutil.copy2(path, backup)
        print(f"Backed up old settings to {backup}")
    path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if remove:
        print(f"Removed {PLUGIN} from {path}. Run `/plugin uninstall {PLUGIN}` if it is still listed.")
    else:
        print(f"Enabled {PLUGIN} (auto-update on) in {path}.")
        print("Start a new Claude Code session; the plugin installs on startup.")

    legacy = path.parent / "skills" / "eli5"
    if legacy.exists() or legacy.is_symlink():
        print(f"note: {legacy} also exists; remove it so the skill does not load twice.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
