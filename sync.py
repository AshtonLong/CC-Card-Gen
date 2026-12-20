"""Refresh the standalone Codex distribution from the Claude Code skill."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "anthropic/skills/anki-deck"
DEST = ROOT / "codex/skills/anki-deck"

# Limit differences to invocation syntax and tool names. Fail if a binding
# changes upstream so an obsolete tool name cannot silently ship.
BINDINGS = {
    "SKILL.md": [
        ("/anki-deck ", "$anki-deck ", 1),
        ("the Agent tool", "the `spawn_agent` tool with `fork_turns=\"none\"`", 2),
        ("SendMessage", "`followup_task`", 2),
    ],
    "references/card_writing.md": [("the Read tool", "`view_image`", 1)],
}


def render(path):
    data = (SOURCE / path).read_bytes()
    if path not in BINDINGS:
        return data
    text = data.decode("utf-8")
    for old, new, count in BINDINGS[path]:
        if text.count(old) != count:
            raise SystemExit(f"Update the tool binding for {old!r} in {path}")
        text = text.replace(old, new)
    return text.encode("utf-8")


def files(root):
    return {p.relative_to(root).as_posix() for p in root.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report drift without writing")
    args = parser.parse_args()
    expected = files(SOURCE)
    metadata = "agents/openai.yaml"
    if not (DEST / metadata).is_file():
        raise SystemExit(f"Missing Codex metadata: {metadata}")
    extra = files(DEST) - expected - {metadata}
    if extra:
        raise SystemExit(f"Review obsolete or unexpected Codex files: {sorted(extra)}")
    changed = []
    for path in sorted(expected):
        target = DEST / path
        data = render(path)
        if target.is_file() and target.read_bytes() == data:
            continue
        changed.append(path)
        if not args.check:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    if args.check and changed:
        raise SystemExit(f"Run python sync.py to refresh: {', '.join(changed)}")
    print(f"Verified {len(expected)} shared files. Updated {len(changed)}.")


if __name__ == "__main__":
    main()
