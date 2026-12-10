"""Rules 1 to 4 and each negation test on hand-built UD v2 graphs (build-plan A5). No parser needed."""
from pipeline.extract.graph import DepGraph, Word
from pipeline.extract.rules import extract_from_graph


def graph(*words):
    """words: (text, lemma, head, deprel), numbered from 1 in order."""
    return DepGraph([Word(i, t, l, h, r) for i, (t, l, h, r) in enumerate(words, start=1)]).add_conj_copies()


def test_r1_amod_uses_noun_lemma_and_surface_opinion():
    # "Comfortable beds"
    g = graph(("Comfortable", "comfortable", 2, "amod"), ("beds", "bed", 0, "root"))
    assert extract_from_graph(g) == [("comfortable", "bed")]


def test_r1_adverb_prefix_and_compound():
    # "very comfortable shower facilities"
    g = graph(("very", "very", 2, "advmod"), ("comfortable", "comfortable", 4, "amod"),
              ("shower", "shower", 4, "compound"), ("facilities", "facility", 0, "root"))
    assert extract_from_graph(g) == [("very comfortable", "shower facility")]


def test_r1_only_one_compound_is_used():
    # "hotel lobby bar" with an amod: only the nearest compound word is kept
    g = graph(("great", "great", 4, "amod"), ("hotel", "hotel", 4, "compound"),
              ("lobby", "lobby", 4, "compound"), ("bar", "bar", 0, "root"))
    assert extract_from_graph(g) == [("great", "lobby bar")]


def test_r2_subject_and_xcomp():
    # "the room felt small"
    g = graph(("the", "the", 2, "det"), ("room", "room", 3, "nsubj"), ("felt", "feel", 0, "root"),
              ("small", "small", 3, "xcomp"))
    assert extract_from_graph(g) == [("small", "room")]


def test_r2_direct_object_becomes_the_opinion_quirk_6():
    # "I love the camera" -> ("camera", "i"), kept for parity with the jar
    g = graph(("I", "I", 2, "nsubj"), ("love", "love", 0, "root"), ("the", "the", 4, "det"),
              ("camera", "camera", 2, "obj"))
    assert extract_from_graph(g) == [("camera", "i")]


def test_r3_copula():
    # "the staff were friendly"
    g = graph(("the", "the", 2, "det"), ("staff", "staff", 4, "nsubj"), ("were", "be", 4, "cop"),
              ("friendly", "friendly", 0, "root"))
    assert extract_from_graph(g) == [("friendly", "staff")]


def test_r4_passive_with_adverb_has_no_prefix():
    # "the room was cleaned badly"
    g = graph(("the", "the", 2, "det"), ("room", "room", 4, "nsubj:pass"), ("was", "be", 4, "aux:pass"),
              ("cleaned", "clean", 0, "root"), ("badly", "badly", 4, "advmod"))
    assert extract_from_graph(g) == [("badly cleaned", "room")]


def test_negation_by_not_on_the_opinion():
    # "the staff were not friendly": UD v2 gives "not" as advmod; it negates and isn't a prefix
    g = graph(("the", "the", 2, "det"), ("staff", "staff", 5, "nsubj"), ("were", "be", 5, "cop"),
              ("not", "not", 5, "advmod"), ("friendly", "friendly", 0, "root"))
    assert extract_from_graph(g) == [("not friendly", "staff")]


def test_negation_by_no_determiner_on_the_aspect():
    # "No real complaints" -> ("not real", "complaint"), as the base project's output has it
    g = graph(("No", "no", 3, "det"), ("real", "real", 3, "amod"), ("complaints", "complaint", 0, "root"))
    assert extract_from_graph(g) == [("not real", "complaint")]


def test_negation_by_not_on_the_verb_in_r2():
    # "the room did not feel small": the head (verb) carries the negation
    g = graph(("the", "the", 2, "det"), ("room", "room", 5, "nsubj"), ("did", "do", 5, "aux"),
              ("not", "not", 5, "advmod"), ("feel", "feel", 0, "root"), ("small", "small", 5, "xcomp"))
    assert extract_from_graph(g) == [("not small", "room")]


def test_negation_by_hypothetical_two_aux_and_cop():
    # "the music could have been better" -> ("not better", "music")
    g = graph(("the", "the", 2, "det"), ("music", "music", 6, "nsubj"), ("could", "could", 6, "aux"),
              ("have", "have", 6, "aux"), ("been", "be", 6, "cop"), ("better", "good", 0, "root"))
    assert extract_from_graph(g) == [("not better", "music")]


def test_one_aux_is_not_hypothetical():
    # "the music would be better"
    g = graph(("the", "the", 2, "det"), ("music", "music", 5, "nsubj"), ("would", "would", 5, "aux"),
              ("be", "be", 5, "cop"), ("better", "good", 0, "root"))
    assert extract_from_graph(g) == [("better", "music")]


def test_conjunct_subjects_each_get_a_pair():
    # "the room and staff were great": enhanced++ copies nsubj to the second conjunct
    g = graph(("the", "the", 2, "det"), ("room", "room", 6, "nsubj"), ("and", "and", 4, "cc"),
              ("staff", "staff", 2, "conj"), ("were", "be", 6, "cop"), ("great", "great", 0, "root"))
    assert extract_from_graph(g) == [("great", "room"), ("great", "staff")]


def test_conjunct_adjectives_each_get_a_pair():
    # "clean and quiet rooms"
    g = graph(("clean", "clean", 4, "amod"), ("and", "and", 3, "cc"), ("quiet", "quiet", 1, "conj"),
              ("rooms", "room", 0, "root"))
    assert extract_from_graph(g) == [("clean", "room"), ("quiet", "room")]


def test_duplicates_are_kept_quirk_3():
    # one word matching two rules gives two pairs: "great location" twice over R1 and R3
    g = graph(("location", "location", 3, "nsubj"), ("is", "be", 3, "cop"), ("great", "great", 0, "root"),
              ("great", "great", 1, "amod"))
    assert extract_from_graph(g) == [("great", "location"), ("great", "location")]


def test_graph_accepts_a_generator():
    # from_stanza passes a generator; the graph must not read it twice
    words = (Word(i, t, t, h, r) for i, (t, h, r) in enumerate([("good", 2, "amod"), ("bed", 0, "root")], 1))
    assert extract_from_graph(DepGraph(words)) == [("good", "bed")]


def test_relative_pronoun_is_replaced_by_its_noun():
    # "a bigger room which was really spacious": enhanced++ links "spacious" to "room", not to "which"
    g = graph(("a", "a", 3, "det"), ("bigger", "big", 3, "amod"), ("room", "room", 0, "root"),
              ("which", "which", 7, "nsubj"), ("was", "be", 7, "cop"), ("really", "really", 7, "advmod"),
              ("spacious", "spacious", 3, "acl:relcl"))
    assert extract_from_graph(g) == [("bigger", "room"), ("really spacious", "room")]
