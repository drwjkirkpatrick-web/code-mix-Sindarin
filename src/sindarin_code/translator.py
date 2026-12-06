"""Longest-match, source-backed English–Sindarin substitution.

Teaching notes:
- Phrases always win over individual words because Tolkien did not write a
  general-purpose word-for-word cipher.
- Plain translation is best effort. Tagged encoding places each replacement in
  an explicit envelope, so arbitrary original text round-trips exactly.
- Existing envelope characters are escaped before substitution. This is why
  even an input such as ``⟦S:fake⟧`` cannot impersonate our own tags.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import re
import unicodedata
from importlib.resources import files
from pathlib import Path
from typing import Iterable

_TOKEN = re.compile(r"\s+|\w+(?:[-’']\w+)*|[^\w\s]", re.UNICODE)
_SPACE = re.compile(r"\s+")
_TAG = re.compile(r"⟦[SE]:[^⟧]*\|(.*?)⟧", re.DOTALL)
_ESC = "⟦ESC:"
_PUNCT = " .!?:;"


@dataclass(frozen=True)
class Translation:
    """A translated string plus simple transparency statistics."""

    text: str
    replacements: int
    matched_tokens: int
    unchanged_tokens: int


@dataclass(frozen=True)
class Rule:
    """One normalized sequence of tokens and its replacement text."""

    key: tuple[str, ...]
    output: str
    identifier: str
    kind: str


def load_database(path: str | Path | None = None) -> dict:
    """Load packaged canon data, or an explicit JSON path for development."""

    if path is None:
        raw = files("sindarin_code").joinpath("canonical.json").read_text("utf-8")
    else:
        raw = Path(path).read_text(encoding="utf-8")
    data = json.loads(raw)
    if data.get("schema") != 1:
        raise ValueError("Unsupported canonical.json schema")
    return data


def _tokenize(text: str) -> list[str]:
    """Split while retaining whitespace and punctuation as separate tokens."""

    return _TOKEN.findall(text)


def _normal_token(token: str) -> str:
    """Normalize case and typographic punctuation, not meaningful accents."""

    token = unicodedata.normalize("NFC", token)
    token = token.translate(str.maketrans({"’": "'", "‘": "'", "–": "-", "—": "-"}))
    return token.casefold()


def _key(tokens: Iterable[str]) -> tuple[str, ...]:
    return tuple(_normal_token(t) for t in tokens if not t.isspace())


def _variants(text: str) -> list[str]:
    """Add a punctuation-light alias without changing the source's spelling."""

    values = [text]
    stripped = text.rstrip(_PUNCT)
    if stripped and stripped != text:
        values.append(stripped)
    return values


def _build_rules(data: dict, direction: str) -> tuple[dict[tuple[str, ...], Rule], int]:
    """Compile aliases and reject ambiguous entries at startup."""

    rules: dict[tuple[str, ...], Rule] = {}
    for kind in ("words", "phrases"):
        for item in data[kind]:
            if direction == "en-s":
                aliases = item["english"] if kind == "words" else [item["english"], *item["english_aliases"]]
                output = item["sindarin"]
            elif direction == "s-en":
                aliases = [item["sindarin"], *item.get("sindarin_aliases", [])]
                output = item["english"] if kind == "phrases" else item["gloss"]
            else:
                raise ValueError(f"Unknown direction: {direction}")
            for alias in aliases:
                for form in _variants(alias):
                    key = _key(_tokenize(form))
                    if not key:
                        continue
                    previous = rules.get(key)
                    if previous and previous.identifier != item["id"]:
                        raise ValueError(
                            f"Ambiguous {direction} alias {form!r}: "
                            f"{previous.identifier!r} versus {item['id']!r}"
                        )
                    rules[key] = Rule(key, output, item["id"], kind)
    longest = max((len(key) for key in rules), default=1)
    return rules, longest


def audit_data(data: dict) -> dict:
    """Validate provenance, uniqueness, and basic canon invariants offline."""

    assert data["schema"] == 1
    assert data["words"] and data["phrases"]
    ids: set[str] = set()
    for item in [*data["words"], *data["phrases"]]:
        assert item["id"] and item["id"] not in ids, f"Duplicate id: {item['id']}"
        ids.add(item["id"])
        assert item["source_url"].startswith("https://"), item["id"]
        assert item["source_ref"], item["id"]
        assert item["attestation"], item["id"]
    forbidden = {"hannon le", "le hannon", "novaer", "navaer"}
    all_text = json.dumps(data, ensure_ascii=False).casefold()
    for form in forbidden:
        assert form not in all_text, f"Neo-Sindarin form leaked into canon data: {form}"
    for group in {p["set"] for p in data["phrases"]}:
        seq = sorted(p["sequence"] for p in data["phrases"] if p["set"] == group and p["sequence"] is not None)
        if seq:
            assert seq == list(range(1, len(seq) + 1)), f"Broken sequence in {group}"
    _build_rules(data, "en-s")
    _build_rules(data, "s-en")
    return {
        "schema": data["schema"],
        "dataset_version": data["dataset_version"],
        "words": len(data["words"]),
        "phrases": len(data["phrases"]),
        "phrase_sets": sorted({p["set"] for p in data["phrases"]}),
        "all_sources_https": True,
    }


class Translator:
    """Translate with canonical longest matches and transparent fallbacks."""

    def __init__(self, data: dict | None = None):
        self.data = data or load_database()
        self._en_rules, self._en_max = _build_rules(self.data, "en-s")
        self._s_rules, self._s_max = _build_rules(self.data, "s-en")

    def _substitute(self, text: str, direction: str, tagged: bool) -> Translation:
        rules, longest = (self._en_rules, self._en_max) if direction == "en-s" else (self._s_rules, self._s_max)
        tokens = _tokenize(text)
        out: list[str] = []
        replacements = matched = 0
        unchanged = 0
        i = 0
        while i < len(tokens):
            if tokens[i].isspace():
                # Never start a match on whitespace: doing so would consume the
                # separator before the next word or phrase.
                out.append(tokens[i])
                i += 1
                continue
            match_j = None
            match_rule = None
            key: list[str] = []
            j = i
            while j < len(tokens):
                token = tokens[j]
                if not token.isspace():
                    key.append(_normal_token(token))
                j += 1
                if len(key) > longest:
                    break
                rule = rules.get(tuple(key))
                if rule is not None and not tokens[j - 1].isspace():
                    # Longer loops overwrite shorter ones: longest match wins.
                    # Never consume trailing whitespace as part of the phrase.
                    match_j, match_rule = j, rule
            if match_rule is not None and match_j is not None:
                matched += len(match_rule.key)
                replacements += 1
                if tagged:
                    prefix = "S" if direction == "en-s" else "E"
                    original = "".join(tokens[i:match_j])
                    out.append(f"⟦{prefix}:{match_rule.output}|{original}⟧")
                else:
                    replacement = match_rule.output
                    if (
                        match_j < len(tokens)
                        and tokens[match_j] in ".,!?;:"
                        and replacement[-1] in ".,!?:;"
                    ):
                        # Keep the user's sentence punctuation instead of
                        # emitting duplicates such as 'minno..' or 'govannen!,'.
                        replacement = replacement[:-1]
                    out.append(replacement)
                i = match_j
                continue
            out.append(tokens[i])
            if not tokens[i].isspace() and re.search(r"\w", tokens[i], re.UNICODE):
                unchanged += 1
            i += 1
        return Translation("".join(out), replacements, matched, unchanged)

    def mix(self, text: str) -> Translation:
        """Best-effort plain English→Sindarin code mixing."""

        return self._substitute(text, "en-s", tagged=False)

    def unmix(self, text: str) -> Translation:
        """Best-effort plain Sindarin→English against the same source data."""

        return self._substitute(text, "s-en", tagged=False)

    def encode(self, text: str) -> str:
        """Losslessly tag substitutions while escaping pre-existing envelopes."""

        escaped = text.replace(_ESC, _ESC + "ESC:")
        escaped = re.sub(
            r"[⟦⟧]",
            lambda m: "⟦ESC:L⟧" if m.group(0) == "⟦" else "⟦ESC:R⟧",
            escaped,
        )
        return self._substitute(escaped, "en-s", tagged=True).text

    def decode(self, text: str) -> str:
        """Restore the original English, including case, punctuation, and whitespace."""

        restored = _TAG.sub(lambda m: m.group(1), text)
        restored = restored.replace("⟦ESC:R⟧", "⟧").replace("⟦ESC:L⟧", "⟦")
        return restored.replace(_ESC + "ESC:", _ESC)

    def lookup(self, query: str) -> list[dict]:
        """Substring-search English, Sindarin, ids, and canonical references."""

        needle = _normal_token(query)
        results = []
        for kind in ("words", "phrases"):
            for item in self.data[kind]:
                haystack = " ".join(str(v) for v in item.values()).casefold()
                if needle in haystack:
                    results.append({"kind": kind, **item})
        return results

    def canon_set(self, name: str) -> list[dict]:
        """Return a named multi-line passage in its original sequence."""

        rows = [p for p in self.data["phrases"] if p["set"] == name]
        if not rows:
            raise KeyError(name)
        return sorted(rows, key=lambda p: (p["sequence"] is None, p["sequence"] or 0))

    def canon_sets(self) -> list[str]:
        return sorted({p["set"] for p in self.data["phrases"] if p["set"] != "phrases"})


def render_translations(data: dict) -> str:
    """Render the JSON source of truth as a readable Markdown translation list."""

    def cell(value: object) -> str:
        return str(value).replace("|", "\\|").replace("\n", " ")

    lines = [
        "# English–Sindarin translation list",
        "",
        "> **Canon only:** Tolkien-attested Late Sindarin, not Neo-Sindarin or film-only forms.",
        "> **Not encryption:** this list provides reversible code mixing and casual obfuscation, not confidentiality.",
        "",
        "Generated from `src/sindarin_code/canonical.json`; do not edit this file by hand.",
        "",
        "## Vocabulary",
        "",
        "| English | Sindarin | Part of speech | Canon reference | Notes |",
        "|---|---|---|---|---|",
    ]
    for w in sorted(data["words"], key=lambda w: w["english"][0]):
        en = ", ".join(w["english"])
        ref = f"[{w['source_ref']}]({w['source_url']})"
        lines.append(f"| {cell(en)} | **{cell(w['sindarin'])}** | {cell(w['pos'])} | {cell(ref)} | {cell(w['notes'])} |")
    lines += ["", "## Canonical phrases", ""]
    for group in sorted({p["set"] for p in data["phrases"]}):
        lines += [f"### `{group}`", "", "| English | Sindarin | Canon reference |", "|---|---|---|"]
        rows = [p for p in data["phrases"] if p["set"] == group]
        rows.sort(key=lambda p: (p["sequence"] is None, p["sequence"] or 0, p["id"]))
        for p in rows:
            ref = f"[{p['source_ref']}]({p['source_url']})"
            lines.append(f"| {cell(p['english'])} | **{cell(p['sindarin'])}** | {cell(ref)} |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
