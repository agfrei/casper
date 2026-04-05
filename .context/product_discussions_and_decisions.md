# Product Discussions & Decisions

## 1. Review selection strategy in `TweakExtractor.extract_single_modification`

Currently the pipeline randomly picks one review flagged with `has_modification: true` per run. It's unclear if this was an intentional product decision or a dev assumption.

Questions to resolve:
- Should every review with modifications generate its own enhanced recipe?
- Should there be a quality filter, e.g. only reviews above a certain star rating threshold?

Related to topic #2 below.

---

## 2. Multiple enhanced recipes from a single original recipe

If we process all modification reviews (not just one random), we need to decide how the pipeline handles that:

- **Option A — One run, multiple outputs**: A single pipeline run processes all qualifying reviews and produces one enhanced recipe per review.
- **Option B — Independent runs**: Each review is an independent pipeline execution. The caller decides how many to run and when.

Tradeoffs around idempotency, cost (LLM calls), and output management need to be discussed before implementing.

---

## 3. `reasoning` and `modification_type` field granularity — moved to `ModificationEdit` level

**Decision made.** Both `reasoning` and `modification_type` were moved from `ModificationObject` down to `ModificationEdit`, so each atomic edit carries its own category and rationale.

Rationale: enables the line-level diff UX requirement ("which community suggestions were applied and why"). Two real-world patterns are handled correctly:
- **Shared reason**: multiple edits with the same reasoning — `EnhancedRecipeGenerator.create_modification_applied` deduplicates using fuzzy similarity (≥0.6 threshold via `SequenceMatcher`) before joining into the high-level `ModificationApplied.reasoning`.
- **Distinct reasons**: each edit carries its own reasoning, all unique ones are surfaced.

`modification_type` deduplication uses plain set (exact match, since they're Literals).

Files changed: `models.py`, `prompts.py` (inline schemas + all `FEW_SHOT_EXAMPLES`), `enhanced_recipe_generator.py`, `tweak_extractor.py`, `pipeline.py`.

---

## 4. Logging the original LLM `find` text alongside the fuzzy match

In `RecipeModifier.apply_edit`, the fuzzy match finds the best-matching line but the log currently only shows the LLM's `find` string. It would be useful for audit purposes to log both:
- The original `find` text as returned by the LLM
- The actual line matched by fuzzy search

Not critical since the source review's full text is already stored in `modifications_applied`. Low priority, but worth doing when improving observability.

---

## 5. Improve narrative quality of `reasoning` and `expected_impact` in the output JSON

Currently `modifications_applied.reasoning` and `enhancement_summary.expected_impact` tend to look the same — both are just a join of the per-edit reasoning strings. The output reads poorly and provides no additional value at the summary level.

Suggestions to explore:
- Use an LLM call to generate a proper human-readable narrative for `expected_impact`, synthesizing all the individual edit reasonings into a coherent summary sentence or two.
- Ensure `modifications_applied.reasoning` reads as a cohesive explanation of the review's intent, not just a concatenation of fragments.

---

## 6. Build a test set and evaluation harness for the pipeline

We need more than manual spot-checking to validate pipeline correctness, especially when iterating on prompts.

Proposal:
- Curate a test set of 5+ hand-verified enhanced recipes (correct `ModificationEdit` extractions, correct fuzzy matches, correct output JSON).
- Use [DeepEval](https://deepeval.com/) to define evaluation metrics and run automated tests against the pipeline output.
- This enables:
  - Regression testing when prompts change
  - Controlled experiments (e.g. few-shot vs zero-shot, GPT-3.5 vs GPT-4o-mini)
  - Quantitative evidence for prompt strategy decisions (see topic #3)

---

## 7. Prompt should return the target section alongside the `find` text

Currently the LLM returns `find` and `target` as separate fields, but `RecipeModifier.apply_edit` searches across the full ingredients or instructions list independently. If the prompt explicitly returned which section (`ingredients`/`instructions`) a `find` text belongs to, the modifier could scope its fuzzy search to only that section — reducing the chance of a false match when similar text appears in both.
