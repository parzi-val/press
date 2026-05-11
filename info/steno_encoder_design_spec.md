# Steno Phonotactic Encoder — Design Spec

## What This Is

A small transformer that scores invented English words for phonotactic validity. Does this word *sound* English? It's one component in a larger word-coining platform, sitting upstream of everything else, filtering phonological garbage before a user's word gets anywhere near publication.

The core bet: instead of encoding phonotactic rules explicitly, we route through stenography.

---

## Why Stenography

Court reporters write at 200+ words per minute by pressing multiple keys at once. One chord encodes one syllable. The keyboard layout maps directly onto syllable structure — left-hand keys are onset consonants, thumbs are vowels, right-hand keys are coda consonants.

That layout is not arbitrary. It was refined over decades of professional use by people whose literal job was to represent spoken English fast and without errors. The chord system encodes what's phonologically natural in English because stenographers needed it to work. If a sound combination breaks the system, it breaks because the combination doesn't occur in natural English speech — not because someone wrote a rule saying it shouldn't.

So instead of writing rules like "ST- is a valid onset, TK- is not," we let the steno chord structure carry that knowledge. A word that maps cleanly to a valid steno representation is phonotactically plausible. A word that produces a broken chord probably isn't.

The key difference from rule-based approaches: the steno system generalizes. Rules are a finite list that someone has to write and maintain. The steno chord space, once encoded as a learned geometric structure, can score phoneme sequences it has never seen — which is exactly the case for invented words.

---

## The Problem With Existing Approaches

**Rule-based phonotactics** gets you most of the way there. English onset clusters are constrained, coda clusters are constrained, vowel patterns have structure. But edge cases accumulate fast. Loanwords broke rules. Native speaker intuition is fuzzy. And the whole point of this system is handling invented words that are specifically pushing edges — a rule-based filter either rejects valid creative combinations or requires constant patching.

**Existing language model embeddings** don't work for a different reason. You can't embed an invented word through BERT or similar. The model has never seen it, so it either UNKs it or fragments it into subword tokens that don't reflect the intended phonology. The embedding you get back tells you the word is unfamiliar. You already knew that.

The steno approach avoids both. The input is a phoneme sequence, not the orthographic word, so the model never touches an unknown token. The scoring is geometric — where does this phoneme sequence land in steno embedding space — rather than a rule lookup.

---

## Architecture

**Input:** ARPABET phoneme sequence. Not the word itself. CMU Pronouncing Dictionary provides phoneme sequences for training; at inference, a phonemizer converts the user's attempted word.

**Encoder:** 3-layer transformer, 4 attention heads, 128-dimensional embeddings, roughly 1-2M parameters total. Trained to map phoneme sequences into steno embedding space. Self-attention over the full phoneme sequence handles context — the same phoneme cluster means different things at a syllable boundary than inside one.

**Training:** Two phases. Phase 1 trains stroke prediction only — pure BCE against soft steno targets, converges in 3-5 epochs (the task is structured enough that more epochs don't help). Phase 2 fine-tunes with InfoNCE — real words as positives, synthetic negatives (shuffled phoneme sequences, random phoneme sampling, known bad onset clusters) as negatives. InfoNCE pulls real word embeddings into coherent neighborhoods without assuming a single cluster, which matters because Germanic and Latinate phoneme patterns are genuinely far apart.

**Target representation:** Each steno chord is a binary vector over 22 key positions. Homophones — "their," "there," "they're" are phonetically identical but use different steno chords — produce multiple valid targets for the same phoneme sequence. The model trains against soft targets (mean of all valid stroke vectors) so it learns the central tendency of valid steno space rather than arbitrarily committing to one stroke.

**Output heads:**
- Stroke predictor: which steno keys are active, binary cross-entropy against soft targets
- Validity scorer: kNN over a reference set of valid word embeddings, scored at inference time — no learned centroid

**Validity score:** Soft kNN over a cached reference set of ~4500 real word embeddings. The query embedding is compared against the reference set via cosine similarity, top-k similarities are averaged, and the result is passed through a sigmoid. No single centroid — the valid region is defined by the actual distribution of real words in embedding space, which is multimodal by construction.

---

## What Self-Attention Does Here

The transformer's self-attention handles homophone disambiguation in context.

The phoneme sequence /ð ɛr/ is ambiguous in isolation. In a longer word, the surrounding phonemes provide a signal. Stenographers disambiguate cognitively using context — they know from what the speaker just said whether "there" means the location or the pronoun. The attention mechanism encodes the same thing structurally, over the phoneme sequence.

For invented words this matters when a user combines roots in ways that create ambiguous junctions. The model resolves those in context rather than scoring each phoneme in isolation.

---

## What the Embedding Is For

The encoder outputs two things: a validity score and an embedding vector. The score filters. The embedding sits in a module interface for whatever comes next.

Phase 2 is a word boundary cleaner — takes two roots smashed together ("sad" + "wandering" = "sadwandering") and smooths the junction into something phonotactically clean. That cleaner needs to query steno phonological space to guide its corrections. The embedding is what it queries.

The interface is intentionally agnostic to downstream architecture. QFormer bridge, seq2seq decoder, something else entirely — the encoder stays frozen and standalone. This is the right call because future architectural decisions are unpredictable, and tightly coupling the encoder to any one bridge design creates unnecessary debt.

---

## What This Is Not

The encoder handles phonotactic validity only. It says nothing about meaning. Semantic overlap with existing words is handled by embedding the user's *description* of the word — not the word itself — and comparing against description embeddings of existing entries. Invented words have no semantic history, so the word token is useless for semantics. The description is the only meaningful semantic signal at creation time.

---

## Empirical Results

Tested on a small probe set after InfoNCE fine-tuning:

| Input | Phonemes | Score |
|---|---|---|
| frustration (real) | F R AH S T R EY SH AH N | 0.9379 |
| frustation (plausible fake) | F R AH S T EY SH AH N | 0.9397 |
| ngum (bad onset) | NG AH M | 0.1565 |
| shtrik (borderline loanword) | SH T R IH K | 0.4325 |
| vlak (Slavic onset) | V L AE K | 0.9999 |
| glump (valid invented) | G L AH M P | 0.9999 |
| ZBTK garbage | Z B T K AE G | 0.1819 |
| random noise | G Z AH B T IH K D | 0.1267 |

The vlak result is worth noting. VL- doesn't occur in native English but the model scores it high — correctly, because "vlak" is pronounceable by English speakers and sits near enough to V-initial and L-initial word neighborhoods in embedding space. The filter is scoring phonetic plausibility, not etymological purity. For a word-coining tool that's the right behavior.

---

## Limitations

The Plover dictionary was built for transcription speed, not linguistic completeness. Rare but valid English phoneme combinations may not appear in Plover because no stenographer needed them at 200 wpm. The model may score some unusual-but-valid words lower than they deserve.

The negative sampling strategy — shuffled phoneme sequences and random phoneme sampling — is synthetic. It's not drawn from real mispronounced or foreign-influenced attempts. The validity boundary learned from synthetic negatives may not generalize to what users actually try.

Both are acceptable for a v1 filter. The score is a soft signal, not a hard gate. Users can override it.

---

## Relation to MIA

The validity scorer uses kNN over cosine similarity in flat normalized embedding space — still the degenerate case of what MIA formalizes. The InfoNCE training pushes the embedding space toward a more meaningful geometry, but the similarity metric is still Euclidean under the hood.

Replacing cosine similarity with a learned Mahalanobis distance (MIA's M = I + LL^T) would let the model weight phonological dimensions non-uniformly — some phoneme transitions matter more than others for English soundingness, and the metric tensor could learn that directly. The kNN scorer would then query the reference set using geodesic distance rather than flat cosine similarity.

This makes the word coiner a downstream application where MIA's geometric interpretation is directly readable: the learned metric M captures the anisotropy of English phonotactics. That's an evaluation axis that doesn't require perplexity benchmarks to interpret. Phase 2 swaps standard attention for MIA attention heads, at which point MIA Experiment 1 results (key norm variance, attention sink analysis) become directly relevant here.

Two projects, one result.
