"""Sandbox entrypoint for predicted-crypto-race-02 (program/v1, stdlib only).

Copies PREDICTED.json from the repository root to /output/PREDICTED.json.
Live trading runs on the entrant's own infrastructure via bot.py; this
sandbox runs offline with no secrets.
"""
import os, shutil, sys
from pathlib import Path

def main() -> int:
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        shutil.copyfile(bot_dir / "PREDICTED.json", output_dir / "PREDICTED.json")
    except OSError as exc:
        print(f"PREDICTED.json could not be copied: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
