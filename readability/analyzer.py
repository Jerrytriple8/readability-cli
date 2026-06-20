"""Core readability analysis engine."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Dict, List

# Dale-Chall word list (3000 familiar words) — abbreviated for package size.
# Full list would be loaded from a data file in production.
DALE_CHALL_WORDS: set[str] = set(
    "a able aboard about above absent accept accident account ache "
    "across act action add address admire adventure afraid after afternoon "
    "again against age ago agree ahead aid air airplane alarm alive allow "
    "almost alone along already also always am among an and angry animal "
    "answer ant any anybody anyhow anyone anything anywhere apart apple "
    "are area arm army around arrive arrow as ask at aunt auto away "
    "baby back bad bag ball banana band bank bar barn base basket bath "
    "be beach bear beat beauty bed bedroom bee been before begin behind "
    "believe bell below bend beside best better between big bill bird "
    "birth birthday bit bite black blade bleed blow blue board boat body "
    "bone book born borrow both bottle bottom bounce bowl box boy brave "
    "bread break breakfast breath brick bridge bright bring broad broke "
    "brother brown brush build burn bus busy but butter buy by cabin cage "
    "cake call calm came camp can candle cap captain car card care careful "
    "carry case cast cat catch cattle cause cave cell center certain chain "
    "chair chance change charge chase cheap check cheese chicken child "
    "children choose church circle city clap class clean clear climb clock "
    "close cloth cloud club coat coffee coin cold collect college color "
    "come comfortable common company compare complete condition connect "
    "consider contain continue control cook cool copper copy corn corner "
    "correct cost cotton count country course cover cow crash crazy cream "
    "cross crowd cry cup cure curly cut daily dance danger dare dark "
    "daughter day dead deal dear death decide deck deep deer depend desk "
    "develop die different dig dinner direction dirt discover dish do "
    "doctor does dog dollar done door dose down draw dream dress drink "
    "drive drop dry duck during dust duty each ear early earth ease east "
    "easy eat edge egg eight either electric else end enemy engine enough "
    "enter equal escape even evening event ever every everybody everyone "
    "everything everywhere exact example except exchange excite excuse "
    "expect experience explain eye face fact fail fair fall familiar "
    "family famous fan fancy far farm fast fat father fault favorite fear "
    "feed feel fellow fence few field fight fill final find finger finish "
    "fire first fish fit five fix flag flat flight floor flower fly fold "
    "follow food foot for force foreign forest forget form forward found "
    "four free fresh friend from front fruit full fun funny fur furniture "
    "further future gain game garden gas gate gather gave general gentle "
    "get gift girl give glad glass glove go goat gold golden gone good "
    "got govern grand grass gray great green greet grew ground group grow "
    "guard guess guide gun hair half hall hand handle hang happen happy "
    "hard harm harvest hat hate have he head health hear heart heat heavy "
    "help her here high hill him his hit hold hole home honest hope horse "
    "hot hour house how however huge human hundred hunger hunt hurry hurt "
    "husband ice idea if imagine important in indeed industry ink inside "
    "instead interest into iron is island it its itself jacket job join "
    "joke joy judge jump just keep kept key kill kind king kitchen knee "
    "knew knife knock know labor lack ladder lady lake land language large "
    "last late laugh law lay lazy lead leaf learn least leave leg lend "
    "lesson let letter level lie life lift light like likely line lion "
    "lip list listen little live load lock lonely long look lord lose lost "
    "lot loud love low luck lunch lung machine made magic mail major make "
    "man manner many map mark market marry match matter may maybe me meal "
    "mean measure meat medicine meet member mention merry message metal "
    "middle might mile milk million mind mine minute miss mix model modern "
    "moment money monkey month moon more morning most mother motion mount "
    "mountain mouse mouth move much music must my myself name narrow nation "
    "nature near necessary neck need neighbor neither nerve nest never new "
    "next nice night nine no noise none nor north nose note nothing notice "
    "now number occur ocean of off offer office often oh oil old on once "
    "one only open opposite or orange order ordinary other our out outside "
    "over own page pain paint pair pan paper parent park part party pass "
    "past path pattern pay peace people per perhaps period person pick "
    "picture pie piece pig pin pink place plain plan plant play please "
    "plenty plow pocket point poison police polite poor position possible "
    "post pour practice prepare present press pretty price prince princess "
    "prize problem produce promise proper proud prove provide public pull "
    "pump pure push put quarter queen question quick quiet quite race "
    "radio rain raise ran rapid rather reach read ready real reason "
    "receive record red remain remember remind remove repeat report "
    "require rest result return rich ride right ring rise river road "
    "rock roll roof room root rope rose round row rub rule rush sad safe "
    "said sail salt same sand sang save saw say scale school science sea "
    "season seat second secret see seed seem seen sell send sentence serve "
    "set settle seven several shake shall shape share sharp she sheep "
    "sheet shelf shine ship shirt shock shoe shoot shop short should "
    "shoulder shout show shut sick side sight sign silence silver simple "
    "since sing sister sit six size skill skin sky sleep slid slip slow "
    "small smell smile smoke snow so soft sold some somebody somehow "
    "someone something sometimes somewhere son song soon sort soul sound "
    "south space speak special speed spend spill spirit split spoke sport "
    "spread spring square stage stamp stand star start state stay step "
    "stick still stone stood stop store story straight strange street "
    "stretch strike strong study subject such sudden sugar suit summer "
    "sun supply suppose sure surprise sweet swim swing table tail take "
    "talk tall tap taste teach team tear tell ten test than thank that "
    "the their them then there these they thick thin thing think third "
    "this those though thought thousand three through throw thus tie till "
    "time tiny tired to today together tomorrow tongue tonight too took "
    "top total touch toward town trade train travel treat tree trick "
    "trip trouble truck true trust try tube turn twelve twenty two type "
    "uncle under understand unhappy until up upon us use useful usual "
    "valley value variety very village visit voice vote wage wait walk "
    "wall want war warm wash waste watch water wave way we weak wear "
    "weather week weight well went were west western what wheat wheel "
    "when where whether which while whisper white who whole whom whose "
    "why wide wife wild will win wind window wing winter wire wise wish "
    "with without woman wonder wonderful wood word work world would write "
    "wrong wrote yard year yellow yes yesterday yet you young your youth "
    "zero zoo".split()
)


@dataclass
class TextStats:
    """Raw text statistics."""
    words: int = 0
    sentences: int = 0
    syllables: int = 0
    characters: int = 0
    complex_words: int = 0  # 3+ syllables (not counting suffixes)
    familiar_words: int = 0  # words in Dale-Chall list


@dataclass
class ReadabilityScores:
    """Computed readability scores."""
    flesch_reading_ease: float = 0.0
    flesch_kincaid_grade: float = 0.0
    gunning_fog: float = 0.0
    coleman_liau: float = 0.0
    smog: float = 0.0
    ari: float = 0.0
    dale_chall: float = 0.0


@dataclass
class AnalysisResult:
    """Full analysis result."""
    stats: TextStats = field(default_factory=TextStats)
    scores: ReadabilityScores = field(default_factory=ReadabilityScores)


def count_syllables(word: str) -> int:
    """Estimate syllable count for an English word."""
    word = word.lower().strip()
    if not word:
        return 0

    # Remove trailing silent-e
    if word.endswith("e") and len(word) > 2 and word[-2] not in "aeiouy":
        word = word[:-1]

    # Count vowel groups
    count = 0
    prev_vowel = False
    for ch in word:
        is_vowel = ch in "aeiouy"
        if is_vowel and not prev_vowel:
            count += 1
        prev_vowel = is_vowel

    return max(count, 1)


def is_complex_word(word: str) -> bool:
    """Check if a word is 'complex' (3+ syllables, not ending in common suffixes)."""
    syls = count_syllables(word)
    if syls < 3:
        return False
    # Words ending in -es, -ed, -ing don't count as complex per Gunning
    w = word.lower()
    if w.endswith(("es", "ed", "ing")):
        return False
    return True


def tokenize(text: str) -> List[str]:
    """Split text into word tokens."""
    return [w for w in re.findall(r"[a-zA-Z']+", text) if len(w) > 0]


def count_sentences(text: str) -> int:
    """Estimate sentence count."""
    sentences = re.split(r'[.!?]+', text)
    return max(len([s for s in sentences if s.strip()]), 1)


def analyze_text(text: str) -> AnalysisResult:
    """Perform full readability analysis on text."""
    words = tokenize(text)
    result = AnalysisResult()

    if not words:
        return result

    stats = result.stats
    stats.words = len(words)
    stats.sentences = count_sentences(text)
    stats.characters = sum(len(w) for w in words)
    stats.syllables = sum(count_syllables(w) for w in words)
    stats.complex_words = sum(1 for w in words if is_complex_word(w))
    stats.familiar_words = sum(1 for w in words if w.lower() in DALE_CHALL_WORDS)

    n = stats.words
    s = stats.sentences
    syl = stats.syllables
    chars = stats.characters
    complex_w = stats.complex_words

    scores = result.scores

    # Flesch Reading Ease
    scores.flesch_reading_ease = round(
        206.835 - 1.015 * (n / s) - 84.6 * (syl / n), 1
    )

    # Flesch-Kincaid Grade Level
    scores.flesch_kincaid_grade = round(
        0.39 * (n / s) + 11.8 * (syl / n) - 15.59, 1
    )

    # Gunning Fog Index
    scores.gunning_fog = round(
        0.4 * ((n / s) + 100 * (complex_w / n)), 1
    )

    # Coleman-Liau Index
    L = (chars / n) * 100  # avg letters per 100 words
    S = (s / n) * 100      # avg sentences per 100 words
    scores.coleman_liau = round(0.0588 * L - 0.296 * S - 15.8, 1)

    # SMOG Index
    if s >= 30:
        scores.smog = round(1.0430 * math.sqrt(complex_w * (30 / s)) + 3.1291, 1)
    else:
        scores.smog = round(1.0430 * math.sqrt(complex_w * (30 / s)) + 3.1291, 1)

    # ARI (Automated Readability Index)
    scores.ari = round(
        4.71 * (chars / n) + 0.5 * (n / s) - 21.43, 1
    )

    # Dale-Chall Readability Score
    pct_unfamiliar = ((n - stats.familiar_words) / n) * 100
    scores.dale_chall = round(
        0.1579 * pct_unfamiliar + 0.0496 * (n / s) + 3.6365, 1
    )

    return result


def flesch_label(score: float) -> str:
    """Get human-readable label for Flesch Reading Ease score."""
    if score >= 90:
        return "Very Easy"
    if score >= 80:
        return "Easy"
    if score >= 70:
        return "Fairly Easy"
    if score >= 60:
        return "Standard"
    if score >= 50:
        return "Fairly Difficult"
    if score >= 30:
        return "Difficult"
    return "Very Confusing"


def dale_chall_label(score: float) -> str:
    """Get human-readable label for Dale-Chall score."""
    if score <= 4.9:
        return "Easy"
    if score <= 5.9:
        return "Fairly Easy"
    if score <= 6.9:
        return "Standard"
    if score <= 7.9:
        return "Fairly Difficult"
    if score <= 8.9:
        return "Difficult"
    return "Very Difficult"
