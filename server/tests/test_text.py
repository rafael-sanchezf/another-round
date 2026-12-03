from djmap.text import best_repair, fold, fold_all, query_patterns, variants


def matches(q: str, text: str) -> bool:
    return any(all(p.search(text) for p in r) for r in query_patterns(q))


def test_fold_strips_accents_and_case():
    assert fold("Me Rehúso") == "me rehuso"
    assert fold("MI CUARTO VS ME REHUSO") == "mi cuarto vs me rehuso"
    assert fold("Xoel Muiños") == "xoel muinos"


def test_broken_spellings_are_repaired():
    assert "Me Rehúso" in variants("Me Reh£so")  # DOS cp850 read as Mac Roman
    assert "RUMBATÓN" in variants("RUMBAT‡N") and "AUTOMÁTICO" in variants("AUTOMµTICO")
    assert "Un Día" in variants("Un Di\u00cc\u0081a")  # decomposed UTF-8 read as Latin-1
    assert "Luigi Beltrán" in variants("Luigi Beltr†n")
    assert "Titi Me Preguntó" in variants("Titi Me PreguntÃ³")  # UTF-8 read as Windows Latin
    assert variants("Me Rehúso") == ["Me Rehúso"]  # a good name is left alone


def test_best_repair_for_display():
    assert best_repair("Me Reh£so x Yonaguni") == "Me Rehúso x Yonaguni"
    assert best_repair("Mil Tequilas x Me Rehúso") == "Mil Tequilas x Me Rehúso"
    assert best_repair("Plain Name") == "Plain Name"


def test_every_spelling_finds_every_spelling():
    names = ["Me Rehúso", "Me Reh£so", "ME REHUSO", "Me Rehuso"]
    for q in names + ["me rehuso", "rehus"]:
        for n in names:
            assert matches(q, fold_all(n)), (q, n)


def test_tokens_match_word_starts_in_any_order():
    t = fold_all("Danny Ocean X Fuego - Me Rehuso X Una Vaina Loca")
    assert matches("rehuso danny", t)
    assert not matches("ehuso", t)
    assert matches("don't", fold_all("Don't You Worry Child"))


def test_unexplained_junk_character_is_a_wildcard():
    assert matches("Reh#so", fold_all("Me Rehúso")) is False  # '#' is punctuation: splits the word
    assert matches("Reh$so", fold_all("Me Rehúso"))  # a stray symbol stands for one letter
