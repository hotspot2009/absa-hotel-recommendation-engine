"""A basic UD dependency graph for one sentence, plus the enhanced++ conjunction copies
the Java extractor relied on (aspect-extractor.md, "Porting it to Python", gap 2)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Word:
    id: int
    text: str
    lemma: str
    head: int
    deprel: str


# Relations whose dependent is copied to every conjunct of that dependent.
SHARED_HEAD_RELATIONS = ("amod", "nsubj", "nsubj:pass", "obj", "xcomp")
# Enhanced++ replaces a relative pronoun with the noun the relative clause modifies.
RELATIVE_PRONOUNS = {"which", "that", "who", "whom"}
RELATIVE_RELATIONS = ("nsubj", "nsubj:pass", "obj")


class DepGraph:
    def __init__(self, words):
        words = list(words)
        self.words = {w.id: w for w in words}
        self.edges = {(w.head, w.deprel, w.id) for w in words if w.head}

    @classmethod
    def from_stanza(cls, sentence):
        return cls(Word(int(w.id), w.text, w.lemma or w.text, int(w.head), w.deprel) for w in sentence.words)

    def ids(self):
        return sorted(self.words)

    def children(self, node: int, rel: str):
        """Dependents of `node` through exactly `rel`, in sentence order."""
        return sorted(dep for head, r, dep in self.edges if head == node and r == rel)

    def child_rels(self, node: int):
        return [(r, dep) for head, r, dep in sorted(self.edges, key=lambda e: e[2]) if head == node]

    def add_conj_copies(self):
        """The enhanced++ links the jar relied on: x -rel-> y and y -conj-> z gives x -rel-> z; a conjunct
        with no subject shares its first conjunct's subject; and a relative pronoun is replaced by the
        noun its clause modifies. Copies are made from the basic edges only."""
        basic = set(self.edges)
        conj = {}
        for head, r, dep in basic:
            if r == "conj":
                conj.setdefault(head, []).append(dep)
        for head, r, dep in basic:
            if r in SHARED_HEAD_RELATIONS:
                for z in conj.get(dep, ()):
                    self.edges.add((head, r, z))
        for x, conjuncts in conj.items():
            subjects = [dep for head, r, dep in basic if head == x and r == "nsubj"]
            for y in conjuncts:
                if subjects and not any(head == y and r == "nsubj" for head, r, _ in basic):
                    for s in subjects:
                        self.edges.add((y, "nsubj", s))
        # "a room which was spacious": noun -acl:relcl-> clause, clause -nsubj-> "which" becomes clause -nsubj-> noun.
        for noun, r, clause in basic:
            if r != "acl:relcl":
                continue
            for head, rel, dep in list(self.edges):
                if head == clause and rel in RELATIVE_RELATIONS and self.words[dep].text.lower() in RELATIVE_PRONOUNS:
                    self.edges.discard((head, rel, dep))
                    self.edges.add((head, rel, noun))
        return self
