"""AspectExtractor: Stanza's parser, loaded once, feeding the ported rules."""
from pathlib import Path

from .. import modelcheck
from .graph import DepGraph
from .rules import extract_from_graph


class AspectExtractor:
    def __init__(self, models_dir: Path = modelcheck.MODELS_DIR, verify: bool = True):
        if verify:
            modelcheck.verify("stanza/", models_dir)
        import stanza  # imported here so the rule tests run without torch

        # The parser's memory grows with its batch's longest sentence. With Stanza's defaults a 200-review
        # chunk of batch 2 peaked above 5 GB and was OOM-killed; with these it peaked at 1.9 GB (measured).
        self.nlp = stanza.Pipeline(
            lang="en", dir=str(models_dir / "stanza"), processors="tokenize,mwt,pos,lemma,depparse",
            download_method=None, use_gpu=False, logging_level="WARN",
            depparse_batch_size=1000, depparse_min_length_to_batch_separately=60)

    @staticmethod
    def pairs_of(doc):
        pairs = []
        for sentence in doc.sentences:
            pairs.extend(extract_from_graph(DepGraph.from_stanza(sentence).add_conj_copies()))
        return pairs

    def extract(self, text: str):
        return self.extract_many([text])[0]

    def extract_many(self, texts):
        """(opinion, aspect) pairs for each text, in the jar's order. Empty texts give []."""
        import stanza

        results = [[] for _ in texts]
        live = [i for i, t in enumerate(texts) if t and t.strip()]
        if live:
            docs = self.nlp.bulk_process([stanza.Document([], text=texts[i]) for i in live])
            for i, doc in zip(live, docs):
                results[i] = self.pairs_of(doc)
        return results
