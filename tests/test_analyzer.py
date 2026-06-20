"""Tests for readability analyzer."""

from readability.analyzer import analyze_text, count_syllables, flesch_label, dale_chall_label


def test_count_syllables():
    assert count_syllables("cat") == 1
    assert count_syllables("hello") == 2
    assert count_syllables("beautiful") == 3
    assert count_syllables("university") >= 4


def test_short_sentence():
    text = "The cat sat on the mat."
    result = analyze_text(text)
    assert result.stats.words == 6
    assert result.stats.sentences >= 1
    # Very simple text can have negative grade (below grade 1)
    assert isinstance(result.scores.flesch_kincaid_grade, float)


def test_longer_text():
    text = (
        "The quick brown fox jumps over the lazy dog. "
        "Pack my box with five dozen liquor jugs. "
        "How vexingly quick daft zebras jump."
    )
    result = analyze_text(text)
    assert result.stats.words == 23
    assert result.stats.sentences == 3
    assert 0 < result.scores.flesch_reading_ease <= 100


def test_flesch_labels():
    assert flesch_label(95) == "Very Easy"
    assert flesch_label(85) == "Easy"
    assert flesch_label(75) == "Fairly Easy"
    assert flesch_label(65) == "Standard"
    assert flesch_label(55) == "Fairly Difficult"
    assert flesch_label(40) == "Difficult"
    assert flesch_label(10) == "Very Confusing"


def test_dale_chall_labels():
    assert dale_chall_label(4.0) == "Easy"
    assert dale_chall_label(5.5) == "Fairly Easy"
    assert dale_chall_label(6.5) == "Standard"
    assert dale_chall_label(7.5) == "Fairly Difficult"
    assert dale_chall_label(8.5) == "Difficult"
    assert dale_chall_label(9.5) == "Very Difficult"


def test_empty_text():
    result = analyze_text("")
    assert result.stats.words == 0
    assert result.stats.sentences == 0


def test_complex_text():
    text = (
        "The implementation of sophisticated methodologies necessitates "
        "comprehensive understanding of interdisciplinary frameworks "
        "and unprecedented organizational restructuring."
    )
    result = analyze_text(text)
    # Complex text should have higher grade level
    assert result.scores.flesch_kincaid_grade > 10
    assert result.scores.gunning_fog > 12


if __name__ == "__main__":
    test_count_syllables()
    test_short_sentence()
    test_longer_text()
    test_flesch_labels()
    test_dale_chall_labels()
    test_empty_text()
    test_complex_text()
    print("All tests passed!")
