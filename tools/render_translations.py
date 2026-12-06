#!/usr/bin/env python3
"""Regenerate docs/TRANSLATIONS.md from the packaged canonical JSON."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sindarin_code.translator import load_database, render_translations  # noqa: E402

out = ROOT / "docs" / "TRANSLATIONS.md"
out.write_text(render_translations(load_database()), encoding="utf-8")
print(out)
