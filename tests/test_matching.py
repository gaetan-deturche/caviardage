"""Word matching: the form you type should never matter."""
import pytest

from caviardage import text


def matches(guess, word, lang):
    return bool(text.keys(guess, lang) & text.keys(word, lang))


@pytest.mark.parametrize("guess,word", [
    ("est", "était"), ("est", "fut"), ("était", "est"), ("fut", "sera"), ("être", "est"), ("est", "être"),
    ("etait", "est"), ("etait", "était"), ("ete", "été"), ("été", "est"),
    ("a", "à"), ("à", "a"), ("a", "ont"), ("A", "à"),
    ("etat", "État"), ("ETAT", "état"),
    ("grand", "grandes"), ("primate", "primates"), ("pont", "ponts"), ("oeil", "yeux"), ("cheval", "chevaux"),
    ("suis", "suivre"), ("suis", "être"), ("de", "d"), ("le", "l"),
    ("de", "du"), ("du", "de"), ("de", "des"), ("des", "de"), ("le", "du"), ("du", "le"), ("le", "des"),
    ("le", "au"), ("au", "le"), ("le", "aux"), ("à", "au"), ("a", "au"), ("au", "à"), ("à", "aux"), ("aux", "à"),
    ("un", "des"), ("des", "un"), ("la", "du"),
])
def test_french_matches(guess, word):
    assert matches(guess, word, "fr")


@pytest.mark.parametrize("guess,word", [
    ("mer", "mère"), ("pont", "mer"), ("est", "pont"), ("mais", "mai"), ("pain", "pont"),
    ("compter", "comptant"), ("voler", "volant"), ("aimer", "aimant"),  # Only very close: see test_closeness.
])
def test_french_stays_separate(guess, word):
    assert not matches(guess, word, "fr")


@pytest.mark.parametrize("guess,word", [
    ("is", "was"), ("was", "be"), ("mouse", "mice"), ("run", "ran"), ("tooth", "teeth"),
    ("primate", "primates"), ("lorises", "loris"), ("loris", "lorises"), ("cafe", "café"),
])
def test_english_matches(guess, word):
    assert matches(guess, word, "en")


@pytest.mark.parametrize("guess,word", [("monkey", "primate"), ("bridge", "river"), ("sea", "see")])
def test_english_stays_separate(guess, word):
    assert not matches(guess, word, "en")


@pytest.mark.parametrize("word,lemma,lang", [
    ("relativité", "relativité", "fr"), ("relativite", "relativité", "fr"), ("RELATIVITE", "relativité", "fr"),
    ("relativités", "relativité", "fr"), ("relativites", "relativité", "fr"), ("Relativités", "relativité", "fr"),
])
def test_plurals_missing_from_the_word_list_are_known(word, lemma, lang):
    assert text.is_real_word(word, lang)
    assert lemma in text.lemmas(word, lang)


@pytest.mark.parametrize("guess,word", [("relativités", "relativité"), ("relativité", "relativités"), ("relativites", "relativité"), ("relativite", "relativité"), ("relativite", "relativités")])
def test_those_plurals_match_their_singular(guess, word):
    assert matches(guess, word, "fr")


@pytest.mark.parametrize("word", ["zzzqxs", "qwertyx", "blorpes"])
def test_nonsense_with_a_plural_ending_is_still_unknown(word):
    assert not text.is_real_word(word, "fr")


def test_known_words_ending_in_s_keep_their_own_meaning():
    assert "mai" not in text.lemmas("mais", "fr")
    assert "pa" not in text.lemmas("pas", "fr")


def test_tokenize_keeps_text_intact():
    sample = "L'histoire du pont, en 1883 : c'est très-long."
    tokens = text.tokenize(sample)
    assert "".join(t["text"] for t in tokens) == sample
    assert [t["text"] for t in tokens if t["word"]][:3] == ["L", "histoire", "du"]


import pytest as _pytest


@_pytest.mark.parametrize("form,verb", [
    ("parlée", "parler"), ("parlées", "parler"), ("parlés", "parler"), ("parlé", "parler"),
    ("connue", "connaître"), ("nées", "naître"), ("arrivées", "arriver"),
])
def test_past_participles_match_their_verb(form, verb):
    from caviardage.text import keys
    assert keys(form, "fr") & keys(verb, "fr")


@_pytest.mark.parametrize("noun,verb", [("parties", "partir"), ("sorties", "sortir"), ("pensées", "penser")])
def test_nouns_from_verbs_stay_apart(noun, verb):
    from caviardage.text import keys
    assert not keys(noun, "fr") & keys(verb, "fr")


@_pytest.mark.parametrize("elided,full", [("lorsqu", "lorsque"), ("puisqu", "puisque"), ("jusqu", "jusque"), ("quoiqu", "quoique"), ("Lorsqu", "lorsque")])
def test_elided_qu_words_match_their_full_form(elided, full):
    from caviardage.text import keys
    assert keys(elided, "fr") & keys(full, "fr")


@_pytest.mark.parametrize("masculine,feminine", [
    ("poète", "poétesse"), ("poètes", "poétesses"), ("prince", "princesse"), ("duc", "duchesse"), ("dieu", "déesse"),
    ("acteur", "actrice"), ("directeur", "directrice"), ("chanteur", "chanteuse"), ("empereur", "impératrice"),
    ("héros", "héroïne"), ("chasseur", "chasseresse"), ("ami", "amie"),
])
def test_feminine_nouns_match_their_masculine(masculine, feminine):
    from caviardage.text import keys
    assert keys(masculine, "fr") & keys(feminine, "fr")


@_pytest.mark.parametrize("word,other", [("jeune", "jeunesse"), ("sage", "sagesse"), ("vite", "vitesse"), ("roi", "reine")])
def test_words_ending_like_feminines_stay_apart(word, other):
    from caviardage.text import keys
    assert not keys(word, "fr") & keys(other, "fr")


def test_an_accented_guess_finds_what_the_plain_one_finds():
    from caviardage.game import Game

    class Scores:
        def in_vocabulary(self, word, lang):
            return True

        def tier(self, a, b, lang):
            return None, 0.0

    article = {"title": "X", "paragraphs": ["Ils ont mangé. Elle a dormi à Paris."], "url": "x"}
    plain = Game(article, "fr", Scores()).guess("a")["state"]
    accented = Game(article, "fr", Scores()).guess("à")["state"]
    found = lambda state: sorted(t["text"] for t in state["tokens"] if t.get("revealed") and t.get("text"))
    assert found(accented) == found(plain) and "ont" in found(plain)
