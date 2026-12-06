"""Convert a punctuator2 Theano pickle into data-only files (npz + json).

Only the numpy constructors the opcode scan found are allowed; anything else aborts.
"""
import io, json, pickle, sys, hashlib
import numpy as np

ALLOWED = {
    ("numpy.core.multiarray", "_reconstruct"),
    ("numpy.core.multiarray", "scalar"),
    ("numpy", "ndarray"),
    ("numpy", "dtype"),
}

class SafeUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) not in ALLOWED:
            raise pickle.UnpicklingError(f"blocked global {module}.{name}")
        mod = "numpy._core.multiarray" if module == "numpy.core.multiarray" else module
        return getattr(__import__(mod, fromlist=[name]), name)

# Parameter order from punctuator2 models.py GRU.__init__ (lines 173-178):
# self.params = [We, Wy, by, Wa_h, Wa_c, ba, Wa_y, Wf_h, Wf_c, Wf_f, bf] + GRU + GRU_f + GRU_b
GRU_LAYER = ["W_x", "W_h", "b", "W_x_h", "W_h_h", "b_h"]
NAMES = ["We", "Wy", "by", "Wa_h", "Wa_c", "ba", "Wa_y", "Wf_h", "Wf_c", "Wf_f", "bf"] \
      + [f"GRU.{n}" for n in GRU_LAYER] + [f"GRU_f.{n}" for n in GRU_LAYER] + [f"GRU_b.{n}" for n in GRU_LAYER]

src, out = sys.argv[1], sys.argv[2]
with open(src, "rb") as f:
    state = SafeUnpickler(f, encoding="latin-1").load()

print("keys:", sorted(state))
print("type:", state["type"], "n_hidden:", state["n_hidden"], "epoch:", state.get("epoch"))
params = state["params"]
assert state["type"] == "GRU", state["type"]
assert len(params) == len(NAMES), (len(params), len(NAMES))
arrays = {}
for name, p in zip(NAMES, params):
    a = np.asarray(p)
    arrays[name] = a
    print(f"  {name:10s} {str(a.shape):16s} {a.dtype}")

# Shape checks that only hold if the name order is right.
H = state["n_hidden"]; V = len(state["x_vocabulary"]); P = len(state["y_vocabulary"])
E = arrays["We"].shape[1]
assert arrays["We"].shape[0] == V
assert arrays["Wy"].shape == (H, P) and arrays["Wa_c"].shape == (2 * H, 2 * H)
assert arrays["GRU_f.W_x"].shape == (E, 2 * H) and arrays["GRU.W_x"].shape == (2 * H, 2 * H)

np.savez(f"{out}/weights.npz", **arrays)
with open(f"{out}/vocab.json", "w", encoding="utf-8") as f:
    json.dump({"x_vocabulary": state["x_vocabulary"], "y_vocabulary": state["y_vocabulary"]}, f, ensure_ascii=False)
with open(f"{out}/meta.json", "w", encoding="utf-8") as f:
    json.dump({
        "source_file": "Demo-Europarl-EN.pcl",
        "source_sha256": hashlib.sha256(open(src, "rb").read()).hexdigest(),
        "type": state["type"], "n_hidden": H, "n_emb": int(E),
        "x_vocabulary_size": V, "y_vocabulary": sorted(state["y_vocabulary"], key=state["y_vocabulary"].get),
        "epoch": state.get("epoch"), "learning_rate": state.get("learning_rate"),
        "validation_ppl_history": [float(x) for x in (state.get("validation_ppl_history") or [])],
        "param_order": NAMES,
    }, f, indent=2)
print("vocab:", V, "punctuation:", sorted(state["y_vocabulary"], key=state["y_vocabulary"].get))
