---
created: 2026-12-06
type: reference
status: complete
tags: [absa, aspect-extraction, corenlp, java, python-port]
---

# The Java aspect extractor, and its Python port

`StanfordAspectExtraction.jar` turned each review into `(opinion, aspect)` pairs between the base project's notebooks 02 and 03. This doc covers what it does, rule by rule, and how the Python port in `pipeline/extract/` rebuilds it for stage s03 of the new pipeline ([architecture.md](../architecture.md)).

## What's in the folder

`reference/clones/corenlpaspectextractor/` (it isn't a git repo):

| File | What it is |
|---|---|
| `StanfordAspectExtraction.jar` | 385 MB fat jar built with Maven on JDK 1.8.0_191 (7 Feb 2019). Bundles Stanford CoreNLP and all its English models. Entry point `com.cs_folks.nlp.CoreNlpADRPATCRIO`. |
| `classes/com/cs_folks/nlp/CoreNlpADRPATCRIO.class` | The real program: `main` plus `aspects_extraction(String)`. |
| `classes/com/cs_folks/nlp/CoreNlpADRPATCR.class` | An earlier test version: the same algorithm inlined into `main`, run on one hard-coded sentence, printed to stdout. |
| `psuedocode.txt` | The author's description of the rules. Mostly right; the differences are listed below. |
| `command.txt`, `test.txt` | The run command, and the test sentence used in `CoreNlpADRPATCR`. |

**There's no source code.** The `.class` files were disassembled with `javap -c -p -constants`, and every rule below comes from that bytecode. I checked the key branches against the bytecode myself: the relation slots, the negation tests, the `"not "` constant and the loop exit. A `classes/META-INF/*.kotlin_module` file suggests the project was set up with Kotlin tooling, but both classes compiled from `.java` files.

## How it runs

```
java -jar StanfordAspectExtraction.jar raw_review_input_file.txt java_output.txt
```

```
CoreNlpADRPATCRIO.main(inPath, outPath)
  for each line in inPath                                one review per line
    aspects_extraction(line)
      new StanfordCoreNLP("tokenize, ssplit, pos, depparse, lemma")    rebuilt for every line
      for each sentence
        graph = enhanced++ dependency graph (Universal Dependencies v1)
        for each word i = 1..graph.size()
          try rule 1, rule 2, rule 3, rule 4     all four, independently
  write one output line per input line:  [("opinion","aspect"), ("opinion","aspect")]
```

Output from the base project's run:

```
input:   Very comfortable beds: smart bathroom, good, shower Lovely facilities, garden, ...
output:  [("very comfortable","bed"), ("smart","bathroom"), ("good","bathroom"), ("lovely","shower facility"), ...]
```

## The four extraction rules

`word` is the token being looked at. `A` is the aspect, `M` the opinion. `x -rel-> y` means y depends on x through relation `rel`.

| Rule | Pattern | Pair | Example |
|---|---|---|---|
| R1 adjective modifier | `A -amod-> M` (word is the noun) | `(M, A)` for each `amod` child | "comfortable beds" -> `("comfortable","bed")` |
| R2 subject + object/complement | `word -nsubj-> A` and `word -(dobj, xcomp, acomp)-> M` | `(M, A)` for every subject and complement pair | "the room felt small" -> `("small","room")` **inferred** |
| R3 copula | `M -nsubj-> A` and `M -cop-> *` (word is M) | `(M, A)` for each subject | "the staff were friendly" -> `("friendly","staff")` **inferred** |
| R4 passive + adverb | `word -nsubjpass-> A` and `word -advmod-> M` | `(M + " " + word, A)` | "the room was cleaned badly" -> `("badly cleaned","room")` **inferred** |

Only R1's examples come from the real output; the others are worked from the pattern. Every rule is checked on every word, so one word can produce pairs from several rules, and nothing removes duplicates. That's why the base project's output has `("great","location"), ("great","location")`.

## How the strings are built

1. **Aspect.** The aspect is the noun's **lemma**, so `beds` becomes `bed`. If the noun has a `compound` child, that child's lemma goes in front: `shower facility`. Only one compound child is used, so "hotel lobby bar" keeps only one of the two compound words. The whole string is lowercased.
2. **Opinion.** The opinion is the word's **surface form**, lowercased, not its lemma.
3. **Adverb prefix** (R1 to R3 only). Each `advmod` child of the opinion is put in front, followed by a space: `very comfortable`. With two adverbs, the order follows Java set iteration, not sentence order. R4 builds its opinion as `adverb + " " + verb` and adds no prefix.
4. **Negation.** `"not "` is put in front of everything else if any of these holds:
   - the opinion, or the head word, has a `neg` child. Which node counts as the head depends on the rule: the noun in R1, the verb in R2 and R4. R3 checks only the opinion.
   - the aspect has a `det` child that's exactly `"no"`. The check is case-sensitive, so a capitalised "No" fails it. The base project's `("not real","complaint")` from "No real complaints" still got its "not". **Inferred:** CoreNLP's UD v1 parser labelled that "No" as `neg`, so the first test caught it.
   - the opinion has **exactly two** `aux` children **and** a `cop` child. "could have been better" matches this and becomes `"not better"`, which the author meant as "this was hypothetical, so not actually good". "would be better", with one aux, doesn't match.

## Where the author's pseudocode is wrong

- n_path2 says `"no" <-neg- A`. The code checks `det`, not `neg`.
- n_path3 says any `aux`. The code needs exactly 2 `aux` plus a `cop`.
- The adverb prefix doesn't apply to R4.
- The output strings carry literal double quotes inside them, and each pair prints as `("m","a")`, comma with no space.

## Quirks

| # | Quirk | Keep in the port? |
|---|---|---|
| 1 | A new CoreNLP pipeline is built for every line, and a new log4j console appender is added each time, so after N lines every log message prints N times. | No. Build the parser once. |
| 2 | If the graph is missing a node index, the loop jumps to the **next sentence** instead of the next word, dropping the rest of that sentence. | No. Skip the word. |
| 3 | Duplicate pairs aren't removed, so VADER in stage 03 counts the same opinion twice. | Keep for the parity test, then decide (open decision 2). |
| 4 | `acomp` and `nn` never match. The parser is UD, and UD has neither relation, so those branches are dead code. **Inferred** from the jar's relation tables, not run. | Drop them. |
| 5 | Enhanced++ subtypes such as `nsubj:xsubj` don't equal `nsubj` in CoreNLP's comparison, so they never match. | Match plain relations only, as the jar did. |
| 6 | R2 treats a direct object as the opinion: "I love the camera" gives `("camera","i")`. **Inferred.** | Keep for parity, flag it. |
| 7 | The quotes are part of the data, and nothing is escaped, so the output can't be parsed safely. | No. Return tuples. |
| 8 | The input reader is never closed. If any line throws, all output is lost, because nothing is written until the end. | No. Write per review. |

## The Python port

The rules are about 6,000 bytes of bytecode, but they come down to four patterns and three negation tests. In Python that's one module of plain functions over a dependency graph.

### The parser: Stanza instead of CoreNLP

[Stanza](https://stanfordnlp.github.io/stanza/depparse.html) is Stanford NLP's Python library. With `processors='tokenize,pos,lemma,depparse'` it gives each word a `lemma`, a `head` and a `deprel`, which is everything the rules read. Stanza only produces **basic** UD dependencies. Its docs say enhanced UD needs a running Java CoreNLP server (`UniversalEnhancer`). Using that server would bring Java back, so the port makes up the gap in Python instead.

There are two gaps.

**1. Relation names changed between UD v1, which the jar used, and UD v2, which Stanza uses.** I checked these on 2026-12-07 by parsing test sentences with Stanza 1.15.1. `camera` came out as `obj`, `room` as `nsubj:pass`, "not" as `advmod`, "No" as `det`, `hotel` as `compound`, and "small" in "felt small" as `xcomp`. "could have been better" gave two `aux` plus a `cop`, so the jar's hypothetical-negation test carries over. There was no `neg` relation anywhere.

| Jar (UD v1) | Port (UD v2) |
|---|---|
| `amod`, `nsubj`, `xcomp`, `cop`, `aux`, `advmod`, `compound`, `det` | same |
| `dobj` | `obj` |
| `nsubjpass` | `nsubj:pass` |
| `neg` | gone in v2. Treat an `advmod` child with lemma `not` or `never`, or a `det` child `no` (any case), as `neg`, and leave those words out of the adverb prefix. |
| `acomp`, `nn` | dead in the jar too (quirk 4). Drop. |

**2. Enhanced++ copies some relations across conjunctions.** In "the room and staff were great", basic UD links only `room` to `great`; Stanza's output confirmed this. Enhanced++ also adds `great -nsubj-> staff`, so the jar produced a pair for both nouns. The port adds the same copies before running the rules:
- if `x -rel-> y` and `y -conj-> z`, add `x -rel-> z` (shared head), for the relations the rules use;
- if `x -conj-> y` and `x -nsubj-> s`, and `y` has no subject, add `y -nsubj-> s` (shared subject).

- if `noun -acl:relcl-> clause` and the clause's subject or object is a relative pronoun (`which`, `that`, `who`, `whom`), replace that pronoun with the noun (relative clauses). The first parity run showed the port pairing opinions with "which" and "who" where the jar had the noun, so this copy was added.

Enhanced++ does more, such as the `xsubj` links. The rules ignored those (quirk 5), so they don't matter.

### Code shape

```
pipeline/extract/
  graph.py       Word, DepGraph from a Stanza sentence; children(node, rel), child_rels(node)
                 add_conj_copies()      the enhanced++ links from point 2 above, all three kinds
  rules.py       rule_amod, rule_nsubj_comp, rule_copula, rule_passive_advmod  -> [(opinion, aspect)]
                 aspect_text, opinion_text, is_negated, extract_from_graph
  extractor.py   AspectExtractor: loads Stanza once; extract(text), extract_many(texts)
  parity.py      the jar-vs-port report below
pipeline/tests/
  test_rules.py  one hand-built graph per rule and per negation test, no parser needed
```

```
extract(text: str) -> list[tuple[str, str]]          # (opinion, aspect), same order as the jar
```

### How we prove it matches: a parity report

The base project left a ready-made answer key: `raw_review_input_file.txt` (43,539 punctuated reviews) and `java_output.txt` (the jar's output for each line). Local copies are in `data/base-project/` ([data/README.md](../../data/README.md)). The report (`pipeline/extract/parity.py`) runs the port on every line, or on a random sample with `--limit`, and compares:

- the share of lines where the pair lists match exactly;
- precision and recall of pairs across all lines, ignoring order;
- the 50 worst lines, written to a report, so the cause is visible: a rename, a missing enhanced++ copy, or the parser itself.

The two parsers are different models, so a 100% match isn't possible; Stanza will sometimes attach a word differently from CoreNLP 3.9. Every gap in the report should trace to a parser difference, not to a rule bug. The first run, on a 1,000-line sample, is in [extractor-parity.md](../reports/extractor-parity.md). No pass mark is set yet; that's open decision 2 in [architecture.md](../architecture.md).

The jar can also run again, locally, to make answers for new sentences such as the rule examples above. Java 21 is installed, but the jar was built on Java 8, and I haven't tried running it.

## Stanza models

The models are in `models/stanza/` ([models/README.md](../../models/README.md)); how they were fetched is in [model-setup.md](../reports/model-setup.md). The parser's batch settings, which keep its memory in bounds, are in [performance.md](../reports/performance.md).

The `.pt` files are PyTorch pickles. All 27 `torch.load` calls in Stanza's package pass `weights_only=True`, which refuses anything but tensors and plain data. So loading them can't run code. The file hashes are in `models/SHA256SUMS`. The files themselves are git-ignored.

## Open decision

1. **Quirks to fix after parity.** The default is to match the jar first, measure, then fix duplicates (quirk 3) and the direct-object opinion (quirk 6), with the parity report showing what each fix changes.
