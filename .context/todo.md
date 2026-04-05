# Pipeline Issues — To Do

## Critical

- [x] **`replace` operation silently fails**: Fixed in `recipe_modifier.py`. Now checks if `new_text == original_text` after the exact `.replace()` and falls back to full line substitution with `edit.replace` if so.

- [x] **Multi-modification extraction is incomplete**: Fixed. `modification_type` and `reasoning` moved from `ModificationObject` to `ModificationEdit`, so each atomic edit carries its own category and rationale. `ModificationApplied` derives a deduplicated high-level summary using fuzzy similarity for reasoning and set dedup for types. Prompts updated accordingly.

## Medium

- [ ] **`prep_time`, `cook_time`, `total_time` always `null`**: Raw JSON uses `preptime`, `cooktime`, `totaltime` (no underscore). `parse_recipe_data` in `pipeline.py` never reads those fields, and the `Recipe` model doesn't define them. All three are always `None` in the enhanced output.

- [ ] **Single-modification assumption in orchestrator**: `apply_modifications_batch` exists in `RecipeModifier` but is never called. `generate_enhanced_recipe` only accepts one `ModificationObject`. The architecture supports batching but the pipeline doesn't use it.

- [ ] **Fragile output path**: `output_dir` defaults to `"data/enhanced"` (relative), which resolves correctly only because `test_pipeline.py` is run from `src/`. This is implicit and will break if the entry point changes.

## Low

- [ ] **No retry on failed review selection**: If the randomly selected review fails extraction, `extract_single_modification` returns `(None, None)` immediately without trying another review from the pool.

- [ ] **`modification_type` field naming inconsistency**: `ChangeRecord.type` uses `"ingredient"` / `"instruction"` (singular) while `ModificationEdit.target` uses `"ingredients"` / `"instructions"` (plural). Works today via an explicit check but is a subtle footgun.

- [ ] **Unused methods — dead code cleanup**: The following methods exist but are never called anywhere. Evaluate whether to wire them up or remove them:
  - `RecipeModifier.validate_modification_safety` (`recipe_modifier.py`)
  - `RecipeModifier.apply_modifications_batch` (`recipe_modifier.py`)
  - `EnhancedRecipeGenerator.generate_comparison_data` (`enhanced_recipe_generator.py`)
  - `TweakExtractor.test_extraction` (`tweak_extractor.py`)
  - `build_few_shot_prompt` (`prompts.py`)
