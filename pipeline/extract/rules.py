"""The Java extractor's four rules and three negation tests, ported to UD v2 relation names.

Source: the bytecode of CoreNlpADRPATCRIO.aspects_extraction, documented in aspect-extractor.md.
Kept for parity: duplicates (quirk 3) and the direct object as opinion (quirk 6).
"""
from .graph import DepGraph

NEGATING_ADVERBS = {"not", "never"}


def is_negator(graph: DepGraph, rel: str, node: int) -> bool:
    """UD v2 has no `neg`: "not"/"never" come as advmod, "no" as det."""
    w = graph.words[node]
    if rel == "advmod":
        return w.lemma.lower() in NEGATING_ADVERBS or w.text.lower() in NEGATING_ADVERBS | {"n't"}
    return rel == "det" and w.text.lower() == "no"


def has_negator(graph: DepGraph, node: int) -> bool:
    return any(is_negator(graph, r, dep) for r, dep in graph.child_rels(node))


def adverbs(graph: DepGraph, node: int):
    return [dep for dep in graph.children(node, "advmod") if not is_negator(graph, "advmod", dep)]


def aspect_text(graph: DepGraph, noun: int) -> str:
    lemma = graph.words[noun].lemma
    compounds = graph.children(noun, "compound")
    if compounds:
        # The jar used one compound child only; take the one nearest the noun.
        lemma = graph.words[compounds[-1]].lemma + " " + lemma
    return lemma.lower()


def is_negated(graph: DepGraph, opinion: int, head: int | None, aspect: int) -> bool:
    if has_negator(graph, opinion) or (head is not None and has_negator(graph, head)):
        return True
    if any(graph.words[d].text.lower() == "no" for d in graph.children(aspect, "det")):
        return True
    # "could have been better": exactly two aux plus a cop marks a hypothetical.
    return len(graph.children(opinion, "aux")) == 2 and bool(graph.children(opinion, "cop"))


def opinion_text(graph: DepGraph, opinion: int, head: int | None, aspect: int) -> str:
    parts = [graph.words[a].text for a in adverbs(graph, opinion)] + [graph.words[opinion].text]
    text = " ".join(parts).lower()
    return ("not " + text) if is_negated(graph, opinion, head, aspect) else text


def rule_amod(graph, word):
    """R1: A -amod-> M, with the word as the noun."""
    return [(opinion_text(graph, m, word, word), aspect_text(graph, word)) for m in graph.children(word, "amod")]


def rule_nsubj_comp(graph, word):
    """R2: word -nsubj-> A and word -(obj|xcomp)-> M."""
    comps = sorted(graph.children(word, "obj") + graph.children(word, "xcomp"))
    return [(opinion_text(graph, m, word, a), aspect_text(graph, a))
            for a in graph.children(word, "nsubj") for m in comps]


def rule_copula(graph, word):
    """R3: M -nsubj-> A and M -cop-> *, with the word as M. Only the opinion is checked for negation."""
    if not graph.children(word, "cop"):
        return []
    return [(opinion_text(graph, word, None, a), aspect_text(graph, a)) for a in graph.children(word, "nsubj")]


def rule_passive_advmod(graph, word):
    """R4: word -nsubj:pass-> A and word -advmod-> M. Opinion is "adverb verb", with no adverb prefix."""
    pairs = []
    for a in graph.children(word, "nsubj:pass"):
        for m in adverbs(graph, word):
            text = (graph.words[m].text + " " + graph.words[word].text).lower()
            if is_negated(graph, m, word, a):
                text = "not " + text
            pairs.append((text, aspect_text(graph, a)))
    return pairs


RULES = (rule_amod, rule_nsubj_comp, rule_copula, rule_passive_advmod)


def extract_from_graph(graph: DepGraph):
    """Every rule on every word, in sentence order. Nothing removes duplicates."""
    pairs = []
    for word in graph.ids():
        for rule in RULES:
            pairs.extend(rule(graph, word))
    return pairs
