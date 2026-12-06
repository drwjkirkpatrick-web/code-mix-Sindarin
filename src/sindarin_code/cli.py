"""Human-friendly command line for canon lookup and reversible code mixing."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from . import __version__
from .translator import Translator, audit_data, render_translations


def _text(values: list[str]) -> str:
    """Join positional text, or read piped input when text is omitted or '-'."""

    if not values or values == ["-"]:
        return sys.stdin.read()
    return " ".join(values)


def _stats(label: str, result) -> None:
    print(
        f"{label}: {result.replacements} replacement(s), "
        f"{result.matched_tokens} matched token(s), "
        f"{result.unchanged_tokens} unchanged word token(s)",
        file=sys.stderr,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sindarin",
        description="Canon-only English–Sindarin code mixing (NOT encryption).",
        epilog="Use mix/unmix for readable output; encode/decode for lossless tagged round-trips.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in {
        "mix": "English → plain Sindarin code mixing",
        "unmix": "Plain Sindarin → English",
        "encode": "English → tagged, losslessly decodable substitution",
        "decode": "Tagged substitution → original English",
    }.items():
        p = sub.add_parser(name, help=help_text)
        p.add_argument("text", nargs="*", help="Text, or '-' / omitted to read stdin")
        if name in ("mix", "unmix"):
            p.add_argument("--stats", action="store_true", help="Print coverage details to stderr")
    p = sub.add_parser("list", help="List the canon data")
    p.add_argument("kind", choices=("words", "phrases"))
    p.add_argument("--set", dest="group", help="Limit phrases to a canonical set")
    p = sub.add_parser("lookup", help="Search both languages and source references")
    p.add_argument("query")
    p.add_argument("--json", action="store_true", help="Emit structured JSON")
    p = sub.add_parser("canon", help="Print a complete canonical phrase set")
    p.add_argument("set", nargs="?", help="Set name; omit to list available sets")
    sub.add_parser("audit", help="Validate data provenance and uniqueness offline")
    sub.add_parser("markdown", help="Regenerate the human-readable translation list")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    tx = Translator()
    try:
        if args.command == "mix":
            result = tx.mix(_text(args.text))
            print(result.text)
            if args.stats:
                _stats("mix", result)
        elif args.command == "unmix":
            result = tx.unmix(_text(args.text))
            print(result.text)
            if args.stats:
                _stats("unmix", result)
        elif args.command == "encode":
            print(tx.encode(_text(args.text)))
        elif args.command == "decode":
            print(tx.decode(_text(args.text)))
        elif args.command == "list":
            rows = tx.data[args.kind]
            if args.kind == "phrases" and args.group:
                rows = [p for p in rows if p["set"] == args.group]
            for item in rows:
                if args.kind == "words":
                    print(f"{item['sindarin']}  =  {item['gloss']}  [{item['source_ref']}]")
                else:
                    print(f"{item['sindarin']}  =  {item['english']}  [{item['source_ref']}]")
        elif args.command == "lookup":
            rows = tx.lookup(args.query)
            if args.json:
                print(json.dumps(rows, ensure_ascii=False, indent=2))
            else:
                for item in rows:
                    if item["kind"] == "words":
                        print(f"{item['sindarin']}  =  {item['gloss']}\n  {item['source_ref']}\n  {item['source_url']}")
                    else:
                        print(f"{item['sindarin']}\n  {item['english']}\n  {item['source_ref']}\n  {item['source_url']}")
                if not rows:
                    print(f"No canon entries found for {args.query!r}", file=sys.stderr)
                    return 1
        elif args.command == "canon":
            if not args.set:
                print("\n".join(tx.canon_sets()))
            else:
                for p in tx.canon_set(args.set):
                    print(f"{p['sindarin']}\n  {p['english']}\n  [{p['source_ref']}]")
        elif args.command == "audit":
            print(json.dumps(audit_data(tx.data), ensure_ascii=False, indent=2))
        elif args.command == "markdown":
            print(render_translations(tx.data), end="")
    except KeyError as exc:
        print(f"Unknown canonical set: {exc.args[0]}", file=sys.stderr)
        return 2
    except (ValueError, AssertionError) as exc:
        print(f"Canon data error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
