"""spec-tools — deterministic helpers for the SDD pipeline spec.

Usage (from the project root):
    python .claude/sdd/spec-tools lint
    python .claude/sdd/spec-tools show <ID> [<ID> ...]
    python .claude/sdd/spec-tools context <epic-NN>
    python .claude/sdd/spec-tools status
    python .claude/sdd/spec-tools preflight <skill> [evolution-NNN | bug-NNN]

Exit codes: 0 = OK, 1 = findings/errors, 2 = usage or environment problem.
"""

import argparse
import sys

sys.dont_write_bytecode = True  # avoid bytecode for the modules (Python may still cache __main__ itself; preflight ignores __pycache__)
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:  # Windows consoles default to a legacy code page
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except AttributeError:
    pass


def _require_yaml() -> None:
    try:
        import yaml  # noqa: F401
    except ImportError:
        print(
            "spec-tools: PyYAML is not installed.\n"
            "Install it with:  python -m pip install --user pyyaml",
            file=sys.stderr,
        )
        sys.exit(2)


def main() -> int:
    parser = argparse.ArgumentParser(prog="spec-tools", description="SDD pipeline spec helpers")
    parser.add_argument("--root", help="project root (default: auto-detect)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("lint", help="validate all spec files against the guides")

    p_show = sub.add_parser("show", help="print complete spec entries by ID")
    p_show.add_argument("ids", nargs="+", metavar="ID")

    p_ctx = sub.add_parser("context", help="context pack for implementing an Epic")
    p_ctx.add_argument("epic", metavar="epic-NN")

    sub.add_parser("status", help="pipeline state overview (facts for /sdd-status)")

    p_pre = sub.add_parser("preflight", help="all git checks of a writing skill: OK / SWITCH / RESUME / STOP")
    p_pre.add_argument("skill", help="skill name, e.g. 06-implement")
    p_pre.add_argument("target", nargs="?", help="evolution-NNN or bug-NNN the skill works on")

    args = parser.parse_args()
    _require_yaml()

    import model

    root = model.find_root(args.root)
    if root is None:
        print("spec-tools: no project root with a spec/ folder found.", file=sys.stderr)
        return 2
    spec = model.Spec(root)

    if args.command == "lint":
        import lint
        return lint.run(spec)
    if args.command == "show":
        import show
        return show.run(spec, args.ids)
    if args.command == "context":
        import context
        return context.run(spec, args.epic)
    if args.command == "status":
        import status
        return status.run(spec)
    if args.command == "preflight":
        import preflight
        return preflight.run(spec, args.skill, args.target)
    return 2


if __name__ == "__main__":
    sys.exit(main())
