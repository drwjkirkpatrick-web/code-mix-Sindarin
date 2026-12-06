"""Behavioral tests for plain mixing, canon display, and exact round-trips."""

import io

from sindarin_code import Translator, load_database
from sindarin_code.cli import main


def test_mix_preserves_separators_and_punctuation():
    tx = Translator()
    result = tx.mix("Well met, friend. Say friend and enter.")
    assert result.text == "Mae govannen, mellon. Pedo mellon a minno."
    assert result.replacements == 3


def test_longest_phrase_wins_over_word_translation():
    tx = Translator()
    assert tx.mix("say friend and enter").text == "Pedo mellon a minno."
    assert tx.mix("speak, friend, and enter").text == "Pedo mellon a minno."


def test_plain_mix_keeps_unknown_words_and_reports_them():
    result = Translator().mix("the orangutan has hope")
    assert result.text == "the orangutan has estel"
    assert result.unchanged_tokens == 3


def test_unmix_is_case_insensitive_and_uses_canonical_english():
    assert Translator().unmix("MAE GOVANNEN").text == "Well met!"


def test_unmix_accepts_documented_spelling_variants():
    tx = Translator()
    assert "I gave Hope" in tx.unmix("Onen i-Estel Edain, ú-chebin estel anim.").text
    assert tx.unmix("Tûl acharn!").text == "Vengeance comes!"
    assert "Glory to the Halflings" in tx.unmix("Aglar 'ni Pheriannath!").text


def test_tagged_roundtrip_restores_original_alias_verbatim():
    tx = Translator()
    original = "Speak, friend, and enter"
    assert tx.decode(tx.encode(original)) == original


def test_tagged_roundtrip_preserves_unicode_newlines_and_unknown_text():
    tx = Translator()
    original = "Friend Ω\nThe moon has hope.\nUnchanged ~ text!"
    assert tx.decode(tx.encode(original)) == original


def test_tagged_roundtrip_cannot_be_confused_by_existing_tags():
    tx = Translator()
    for original in (
        "already ⟦S:fake⟧ friend",
        "literal ⟦ESC:R⟧ and ⟦ESC:L⟧",
        "nested-looking ⟦ESC:fake⟧ second",
    ):
        assert tx.decode(tx.encode(original)) == original


def test_lookup_finds_both_languages_and_source_references():
    tx = Translator()
    assert any(row["id"] == "well-met" for row in tx.lookup("govannen"))
    assert any(row["id"] == "friend" for row in tx.lookup("PE17/41"))
    assert any(row["id"] == "halfling" for row in tx.lookup("hobbit"))
    assert tx.lookup("no-such-word-xyzzy") == []


def test_canon_sets_return_complete_ordered_passages():
    tx = Translator()
    elbereth = tx.canon_set("a-elbereth")
    assert len(elbereth) == 7
    assert elbereth[0]["sindarin"] == "A Elbereth Gilthoniel"
    assert elbereth[-1]["sindarin"] == "nef aear, sí nef aearon!"
    assert len(tx.canon_set("ae-adar-nin")) == 5


def test_cli_mix_and_stats(capsys):
    assert main(["mix", "well met friend", "--stats"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "Mae govannen! mellon\n"
    assert "replacement" in captured.err


def test_cli_encode_decode(capsys):
    assert main(["encode", "well met"]) == 0
    encoded = capsys.readouterr().out.strip()
    assert "Mae govannen!" in encoded and "well met" in encoded
    assert main(["decode", encoded]) == 0
    assert capsys.readouterr().out == "well met\n"


def test_cli_stdin_and_canon(capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("friend"))
    assert main(["mix", "-"]) == 0
    assert capsys.readouterr().out == "mellon\n"
    assert main(["canon", "a-elbereth"]) == 0
    output = capsys.readouterr().out
    assert "silivren penna míriel" in output
    assert "Na-chaered palan-díriel" in output


def test_cli_audit_and_missing_lookup(capsys):
    assert main(["audit"]) == 0
    assert '"words": 60' in capsys.readouterr().out
    assert main(["lookup", "no-such-word-xyzzy"]) == 1
    assert "No canon entries" in capsys.readouterr().err


def test_default_packaged_data_loads():
    assert len(load_database()["words"]) == 60
