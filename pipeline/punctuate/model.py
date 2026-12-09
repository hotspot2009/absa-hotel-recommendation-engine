"""numpy port of punctuator2's forward pass (models.py GRU, lines 180-220) and its
inference loop (play_with_model.py punctuate). No Theano, no pickle.

The weights come from models/punctuator/, converted by tools/convert_punctuator2.py.
"""
import json
import re
from pathlib import Path

import numpy as np

from .. import modelcheck

SPACE = "_SPACE"
END = "</S>"
UNK = "<UNK>"
NUM = "<NUM>"
EOS_TOKENS = {".PERIOD", "?QUESTIONMARK", "!EXCLAMATIONMARK"}
MAX_SEQUENCE_LEN = 50  # data.py
_NUMBER = re.compile(r"^[0-9][0-9.,:/-]*$")


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


class _GRULayer:
    def __init__(self, w, prefix):
        self.W_x, self.W_h, self.b = w[f"{prefix}.W_x"], w[f"{prefix}.W_h"], w[f"{prefix}.b"]
        self.W_x_h, self.W_h_h, self.b_h = w[f"{prefix}.W_x_h"], w[f"{prefix}.W_h_h"], w[f"{prefix}.b_h"]
        self.n = self.W_h_h.shape[0]

    def step(self, x_t, h_tm1):
        rz = _sigmoid(x_t @ self.W_x + h_tm1 @ self.W_h + self.b)
        r, z = rz[..., : self.n], rz[..., self.n:]
        h = np.tanh(x_t @ self.W_x_h + (h_tm1 * r) @ self.W_h_h + self.b_h)
        return z * h_tm1 + (1.0 - z) * h


class Punctuator:
    def __init__(self, models_dir: Path = modelcheck.MODELS_DIR, verify: bool = True):
        if verify:
            modelcheck.verify("punctuator/", models_dir)
        d = models_dir / "punctuator"
        with np.load(d / "weights.npz", allow_pickle=False) as npz:
            w = {k: npz[k] for k in npz.files}
        vocab = json.loads((d / "vocab.json").read_text(encoding="utf-8"))
        self.word_vocabulary = vocab["x_vocabulary"]
        self.reverse_punctuation = {i: p for p, i in vocab["y_vocabulary"].items()}
        self.We, self.Wy, self.by = w["We"], w["Wy"], w["by"]
        self.Wa_h, self.Wa_c, self.ba, self.Wa_y = w["Wa_h"], w["Wa_c"], w["ba"], w["Wa_y"]
        self.Wf_h, self.Wf_c, self.Wf_f, self.bf = w["Wf_h"], w["Wf_c"], w["Wf_f"], w["bf"]
        self.gru, self.gru_f, self.gru_b = _GRULayer(w, "GRU"), _GRULayer(w, "GRU_f"), _GRULayer(w, "GRU_b")
        self.n_hidden = self.Wy.shape[0]
        self.dtype = self.We.dtype

    # --- the network -------------------------------------------------------------------

    def predict(self, ids):
        """Punctuation class for the slot after each word but the last: len(ids) - 1 values."""
        return self.predict_batch(np.asarray([ids]))[0].tolist()

    def predict_batch(self, ids):
        """ids: (B, T) sequences of one length T. Returns (B, T-1) classes. Batching changes nothing
        about the maths, because no padding is needed when every sequence has the same length."""
        x = self.We[ids]
        B, T = ids.shape
        H = self.n_hidden
        h_f = np.zeros((B, H), self.dtype)
        h_b = np.zeros((B, H), self.dtype)
        fwd, bwd = [], []
        for t in range(T):
            h_f = self.gru_f.step(x[:, t], h_f)
            h_b = self.gru_b.step(x[:, T - 1 - t], h_b)
            fwd.append(h_f)
            bwd.append(h_b)
        context = np.concatenate([np.stack(fwd, 1), np.stack(bwd, 1)[:, ::-1]], axis=2)  # (B, T, 2H)
        projected = context @ self.Wa_c + self.ba

        h = np.zeros((B, H), self.dtype)
        out = np.empty((B, T - 1), np.int64)
        for t in range(1, T):  # no punctuation slot before the first word
            h_a = np.tanh(projected + (h @ self.Wa_h)[:, None, :])
            alphas = np.exp(h_a @ self.Wa_y)
            alphas = alphas / alphas.sum(axis=1, keepdims=True)
            weighted = (context * alphas[:, :, None]).sum(axis=1)
            h = self.gru.step(context[:, t], h)
            lfc = weighted @ self.Wf_c
            fw = _sigmoid(lfc @ self.Wf_f + h @ self.Wf_h + self.bf)
            z = (lfc * fw + h) @ self.Wy + self.by
            out[:, t - 1] = np.argmax(z, axis=1)  # argmax of softmax(z) is argmax of z
        return out

    # --- the inference loop ------------------------------------------------------------

    def to_key(self, word: str) -> str:
        """The vocabulary entry a raw word is looked up as. The demo vocabulary is lowercase."""
        key = word.lower()
        if key not in self.word_vocabulary and _NUMBER.match(key):
            return NUM
        return key

    def punctuate_keys(self, keys):
        """play_with_model.punctuate, returning the mark after each key (the last one before END)."""
        return self.punctuate_keys_many([keys])[0]

    def punctuate_keys_many(self, key_lists):
        """The original loop run for many texts at once. Each round takes every unfinished text's next
        window of up to MAX_SEQUENCE_LEN words, and windows of equal length share one forward pass."""
        punct_tokens = set(self.reverse_punctuation.values())
        texts = [[k for k in keys if k not in punct_tokens] + [END] for keys in key_lists]
        unk = self.word_vocabulary[UNK]
        marks = [[] for _ in texts]
        cursor = [0] * len(texts)
        active = [n for n, t in enumerate(texts) if len(t) > 1]
        while active:
            by_length = {}
            for n in active:
                by_length.setdefault(len(texts[n][cursor[n]:cursor[n] + MAX_SEQUENCE_LEN]), []).append(n)
            still = []
            for length, group in by_length.items():
                subs = [texts[n][cursor[n]:cursor[n] + length] for n in group]
                ids = np.array([[self.word_vocabulary.get(w, unk) for w in sub] for sub in subs])
                predicted = self.predict_batch(ids)
                for n, sub, row in zip(group, subs, predicted):
                    punctuations = [self.reverse_punctuation[int(p)] for p in row]
                    last_eos = 0
                    for j, p in enumerate(punctuations):
                        if p in EOS_TOKENS:
                            last_eos = j + 1
                    step = len(sub) - 1 if sub[-1] == END or not last_eos else last_eos
                    marks[n].extend(punctuations[:step])
                    if sub[-1] != END:
                        cursor[n] += step
                        still.append(n)
            active = still
        return marks

    def punctuate_many(self, texts):
        words = [t.split() for t in texts]
        marks = self.punctuate_keys_many([[self.to_key(w) for w in ws] for ws in words])
        return [" ".join(w if m == SPACE else w + m[0] for w, m in zip(ws, ms)) for ws, ms in zip(words, marks)]

    def punctuate(self, text: str) -> str:
        """Readable text: each word keeps its case, and a predicted mark is attached to it."""
        return self.punctuate_many([text])[0]


def raw_format(keys, marks) -> str:
    """The original script's output format, for the parity check against Theano."""
    out = [keys[0]]
    for j, m in enumerate(marks):
        out.append(" " + m + " " if m != SPACE else " ")
        if j < len(marks) - 1:
            out.append(keys[1 + j])
    return "".join(out)
