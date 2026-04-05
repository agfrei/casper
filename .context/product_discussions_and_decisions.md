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
