"""Canon provenance tests: fail if reconstruction leaks into the dataset."""

from sindarin_code.translator import audit_data, load_database, render_translations


DATA = load_database()


def by_id(rows, identifier):
    return next(row for row in rows if row["id"] == identifier)


def test_dataset_counts_and_version():
    assert DATA["schema"] == 1
    assert DATA["dataset_version"] == "1.0.0"
    assert len(DATA["words"]) == 60
    assert len(DATA["phrases"]) == 33


def test_ids_are_unique_across_words_and_phrases():
    identifiers = [r["id"] for kind in ("words", "phrases") for r in DATA[kind]]
    assert len(identifiers) == len(set(identifiers)) == 93


def test_every_entry_has_attestation_and_https_source():
    for kind in ("words", "phrases"):
        for row in DATA[kind]:
            assert row["source_url"].startswith("https://"), row["id"]
            assert row["source_ref"], row["id"]
            assert "Tolkien-attested" in row["attestation"], row["id"]


def test_no_neo_sindarin_or_quenya_favorites_leaked():
    text = str(DATA).casefold()
    for forbidden in ("hannon le", "le hannon", "novaer", "navaer", "namárië"):
        assert forbidden not in text


def test_exact_canonical_spellings_are_not_modernized():
    expected = {
        "well-met": "Mae govannen!",
        "run-swift": "Noro lim, noro lim, Asfaloth!",
        "moria-password": "Pedo mellon a minno.",
        "moria-doors": "Ennyn Durin aran Moria:",
        "fire-saving": "Naur an edraith ammen!",
        "gilraen-linnod": "Ónen i-Estel Edain, ú-chebin estel anim.",
        "elbereth-gazed": "Na-chaered palan-díriel",
        "elbereth-ocean": "nef aear, sí nef aearon!",
        "his-friends": "mhellyn în",
        "my-heart-tells-me": "Guren bêd enni.",
        "our-father": "Ae Adar nín i vi Menel",
        "hallowed-name": "no aer i eneth lín",
        "thy-kingdom-come": "tolo i arnad lín",
        "daily-bread": "Anno ammen sír imbas ilaurui vín",
    }
    for identifier, form in expected.items():
        assert by_id(DATA["phrases"], identifier)["sindarin"] == form


def test_documented_spelling_variants_survive():
    assert "Onen i-Estel Edain, ú-chebin estel anim." in by_id(DATA["phrases"], "gilraen-linnod")["sindarin_aliases"]
    assert "Tûl acharn!" in by_id(DATA["phrases"], "vengeance-comes")["sindarin_aliases"]
    assert "Aglar 'ni Pheriannath!" in by_id(DATA["phrases"], "cormallen-glory")["sindarin_aliases"]


def test_canonical_set_sequences_are_contiguous():
    expected = {"a-elbereth": 7, "ae-adar-nin": 5, "moria-gate": 4, "cormallen": 4, "gilraen-linnod": 1}
    for group, count in expected.items():
        rows = sorted((p for p in DATA["phrases"] if p["set"] == group), key=lambda p: p["sequence"])
        assert [p["sequence"] for p in rows] == list(range(1, count + 1))


def test_sensitive_glosses_are_explicitly_qualified():
    assert "tentative" in by_id(DATA["words"], "daughter")["notes"]
    assert "physical organ" in by_id(DATA["words"], "heart")["notes"]
    assert "inferred" in by_id(DATA["words"], "holy")["notes"]


def test_source_spot_checks():
    friend = by_id(DATA["words"], "friend")
    assert "LotR/305" in friend["source_ref"]
    assert "PE17/41" in friend["source_ref"]
    assert by_id(DATA["words"], "flower")["source_ref"] == "PE17/153"
    assert by_id(DATA["phrases"], "run-swift")["source_ref"].endswith("p. 18")


def test_audit_checks_aliases_and_provenance():
    report = audit_data(DATA)
    assert report["words"] == 60
    assert report["phrases"] == 33
    assert report["all_sources_https"] is True


def test_human_translation_list_is_generated_from_data():
    markdown = render_translations(DATA)
    assert "**mellon**" in markdown
    assert "**A Elbereth Gilthoniel**" in markdown
    assert "not encryption" in markdown.casefold()
    assert markdown.count("https://") >= 93
