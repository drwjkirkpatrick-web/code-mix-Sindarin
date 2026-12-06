# code-mix-Sindarin 🌟

[![Tests](https://github.com/drwjkirkpatrick-web/code-mix-Sindarin/actions/workflows/tests.yml/badge.svg)](https://github.com/drwjkirkpatrick-web/code-mix-Sindarin/actions/workflows/tests.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Canon entries](https://img.shields.io/badge/canon%20entries-93-purple.svg)](src/sindarin_code/canonical.json)
[![26 tests passing](https://img.shields.io/badge/tests-26%20passing-brightgreen.svg)](tests)

**Trade a few English words for Tolkien’s actual Sindarin. Keep the rest. Learn something. Reverse it later.**

This is a tiny offline tool for friends who want to play with real Elvish—not a random fantasy-name generator. It uses **60 attested vocabulary entries and 33 canonical phrase records**, including _A Elbereth Gilthoniel_, the Moria-gate inscription, Cormallen praise, Gilraen’s _Linnod_, and _Ae Adar nín_.[1][7][13][22]

> **Not encryption.** Sindarin code mixing can confuse someone who cannot read it, but it cannot protect a secret. The dictionary is public, substitutions are deterministic, there is no key, and reversing plain text is often trivial. Use this for fun and learning, never for passwords, health information, private messages, or anything sensitive.

## What makes it useful

- **Canon first.** Only Tolkien-attested Late Sindarin. Earlier Noldorin/Gnomish stages and modern Neo-Sindarin are kept separate rather than silently blended.[1][3]
- **Every entry is sourced.** The JSON carries a canon reference, source URL, attestation status, and editorial notes.
- **Phrases before words.** “Say friend and enter” becomes Tolkien’s actual _Pedo mellon a minno_, not an invented word-by-word approximation.[15]
- **Unknown text stays visible.** The tool does not invent grammar for unsupported ideas.
- **Two modes.** Plain code mixing is readable; tagged encoding preserves the original English for an exact round-trip.
- **No runtime dependencies.** Python 3.10+ and the standard library are enough.

## Quick start

```bash
git clone https://github.com/drwjkirkpatrick-web/code-mix-Sindarin.git
cd code-mix-Sindarin
python3 -m venv .venv
.venv/bin/python -m pip install -e .
```

### Mix English into Sindarin

```console
$ .venv/bin/sindarin mix "Well met, friend. Say friend and enter."
Mae govannen, mellon. Pedo mellon a minno.

$ .venv/bin/sindarin mix "The sun and moon give hope." --stats
The Anor and Ithil give estel.
mix: 3 replacement(s), 3 matched token(s), 3 unchanged word token(s)
```

Unsupported words such as _The_, _and_, and _give_ remain English. That honesty is intentional: canonical Sindarin is not a complete everyday language, and Tolkien left conflicting and unfinished grammatical material.[3]

### Translate canonical Sindarin back

```console
$ .venv/bin/sindarin unmix "Noro lim, noro lim, Asfaloth!"
Run swift, run swift, Asfaloth!

$ .venv/bin/sindarin lookup hope
estel  =  hope, trust
  LotR/1061; MR/320, 330, 470; PE17/117; UT/313; WJ/318
  https://eldamo.org/content/words/word-2277369249.html
```

### Lossless tagged round-trips

```console
$ .venv/bin/sindarin encode "friend"
⟦S:mellon|friend⟧

$ .venv/bin/sindarin decode "⟦S:mellon|friend⟧"
friend
```

The left side of each tag is the canonical Sindarin replacement; the right side preserves your original words, capitalization, spacing, and punctuation. Existing tag-like text is escaped, so even `⟦S:fake⟧` cannot fool the decoder.

Plain `mix`/`unmix` is best effort and not guaranteed to reverse exactly. Use `encode`/`decode` whenever lossless recovery matters.

## Canonical passages

```console
$ .venv/bin/sindarin canon
a-elbereth
ae-adar-nin
cormallen
gilraen-linnod
moria-gate

$ .venv/bin/sindarin canon a-elbereth
A Elbereth Gilthoniel
  O Elbereth Star-kindler,
  [The Lord of the Rings II.1; The Road Goes Ever On, pp. 61–65]
silivren penna míriel
  white glittering and sparkling like jewels
  [The Lord of the Rings II.1; The Road Goes Ever On, pp. 61–65]
...
```

The complete bilingual list is generated in **[docs/TRANSLATIONS.md](docs/TRANSLATIONS.md)**. The single source of truth is **[`src/sindarin_code/canonical.json`](src/sindarin_code/canonical.json)**.

## What “canon” means here

For this project, canon means **Tolkien-attested Late Sindarin**, roughly the language of _The Lord of the Rings_ period and afterward. It does **not** mean “anything found on an Elvish phrase website.”[1]

- **Included:** attested forms, attested phrases, documented spelling variants, and explicit notes where an English gloss is inferred.
- **Excluded:** fan neologisms, film-only constructions, and earlier Noldorin forms presented as mature Sindarin.
- **Examples excluded:** _hannon le_ / _le hannon_ (“thank you”) is a movie-era Neo-Sindarin construction; _novaer_ / _navaer_ (“farewell”) is marked as a Neo-Sindarin neologism.[20][21]
- **No fluent translation promise:** full sentences are only translated when they are attested phrases. Everything else is lexical code mixing with unknown words preserved.

See **[docs/CANON.md](docs/CANON.md)** for the editorial policy and **[SECURITY.md](SECURITY.md)** for the security boundary.

## Development

```bash
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python -m compileall -q src tests tools
.venv/bin/python -m pytest -q
.venv/bin/python tools/render_translations.py
.venv/bin/sindarin audit
```

Project layout:

```text
src/sindarin_code/
  canonical.json    # sourced vocabulary and phrases
  translator.py     # longest-match engine, tagged round-trips, validation
  cli.py            # mix/unmix/encode/decode/lookup/canon commands
tests/              # data and behavioral tests
docs/               # canon policy and generated bilingual list
tools/              # documentation generator
.github/workflows/  # compile, test, audit, generated-doc check
```

## License and attribution

Original code and documentation are **MIT licensed**. Tolkien’s language texts and quoted source material remain the property of their respective rights holders; this project does not claim ownership of them. Short forms and passages are included for research and language study with per-entry attribution. See **[NOTICE](NOTICE)**.

## Sources

[1] https://eldamo.org/content/language-pages/lang-s.html — Eldamo: Sindarin
[3] https://www.eldamo.org/general/motivations-and-methodology.html — Eldamo: Motivations and Methodology
[7] https://glaemscrafu.jrrvf.com/english/aelberethgilthoniel.html — Glaemscrafu: A Elbereth Gilthoniel
[13] https://glaemscrafu.jrrvf.com/english/ainavedui.html — Glaemscrafu: Glorfindel's Greeting
[15] https://glaemscrafu.jrrvf.com/english/portesmoria.html — Glaemscrafu: Moria Gate Inscription
[20] https://eldamo.org/content/words/word-2772556329.html — Eldamo: Neo-Sindarin anna-
[21] https://eldamo.org/content/words/word-3716135431.html — Eldamo: Neo-Sindarin novaer
[22] https://glaemscrafu.jrrvf.com/english/aeadarnin.html — Glaemscrafu: Ae Adar Nin
