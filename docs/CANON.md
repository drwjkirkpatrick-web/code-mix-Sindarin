# Canon policy

## Scope

The dataset treats **Late Sindarin (approximately 1950–1973)** as its working canon. Eldamo’s Late Sindarin section uses the same scope and keeps Noldorin, Gnomish, and Neo-Sindarin separate.[1] Earlier texts may be discussed in source notes, but they are not promoted into the translation list as mature Sindarin.

## Inclusion requirements

Every vocabulary or phrase record must have:

1. A Tolkien-attested form.
2. A stable unique ID.
3. A publication/manuscript reference in `source_ref`.
4. An HTTPS page in `source_url` that a reader can inspect.
5. An attestation label and notes for inferred glosses, inflected forms, or rejected narrative context.

The primary online references are Eldamo’s source-separated lexicon and Glǽmscrafu’s corpus of attested texts.[1][3][6] _Parma Eldalamberon_ 17 supplies many detailed explanations, but it is unfinished and contains speculative material, so individual context matters.[5][9]

## Exclusions

- **Neo-Sindarin neologisms:** modern fan reconstructions are not labeled canon. In particular, _hannon le_ / _le hannon_ is associated with David Salo’s film work, while _novaer_ / _navaer_ is explicitly marked Neo-Sindarin.[20][21]
- **Quenya:** famous phrases such as _Namárië_ and _Elen síla lúmenn’ omentielvo_ are not Sindarin and do not belong in this dataset.
- **Unmarked modern assembly:** “assemble a few attested words and call the sentence canonical” is not allowed.
- **Normalization by modernization:** original accents and variants such as _Ónen/Onen_ and _Tôl/Tûl acharn_ are retained.[17][19]

## What translation means here

Canonical phrases are matched verbatim before individual vocabulary. Everything else is lexical substitution. The tool does not infer mutations, declensions, verb conjugations, or syntax for unlisted sentences. The _King’s Letter_ is included as late linguistic attestation, while its rejected-epilogue narrative status is made explicit.[8]

## Data maintenance

Edit `src/sindarin_code/canonical.json`, then run:

```bash
.venv/bin/python tools/render_translations.py
.venv/bin/python -m pytest -q
.venv/bin/sindarin audit
```

New entries that cannot satisfy the provenance requirements should belong in a separately labeled research/Neo-Sindarin dataset, not this one.

## Sources

[1] https://eldamo.org/content/language-pages/lang-s.html — Eldamo: Sindarin
[3] https://www.eldamo.org/general/motivations-and-methodology.html — Eldamo: Motivations and Methodology
[5] https://eldamo.org/content/references/ref-PE17.html — Eldamo: PE17 References
[6] https://glaemscrafu.jrrvf.com/english/sindarin.html — Glaemscrafu: Sindarin
[8] https://glaemscrafu.jrrvf.com/english/lettreduroi.html — Glaemscrafu: King's Letter
[9] https://tolkiengateway.net/wiki/Parma_Eldalamberon_17 — Tolkien Gateway: Parma Eldalamberon 17
[17] https://glaemscrafu.jrrvf.com/english/linnod.html — Glaemscrafu: Gilraen's Linnod
[19] https://glaemscrafu.jrrvf.com/english/hurinsindarin.html — Glaemscrafu: Hurin's Threat
[20] https://eldamo.org/content/words/word-2772556329.html — Eldamo: Neo-Sindarin anna-
[21] https://eldamo.org/content/words/word-3716135431.html — Eldamo: Neo-Sindarin novaer
