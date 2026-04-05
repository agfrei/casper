# Project Structure

```
.
├── data/                        # Raw scraped recipe JSON files
│   ├── recipe_<id>_<name>.json  # Original recipe with reviews
│   └── enhanced/                # Enhanced recipe outputs (reference copies)
├── src/
│   ├── llm_pipeline/            # Core pipeline package
│   │   ├── models.py            # Pydantic models (Recipe, Review, ModificationObject, EnhancedRecipe, etc.)
│   │   ├── pipeline.py          # LLMAnalysisPipeline — main orchestrator
│   │   ├── tweak_extractor.py   # Step 1: LLM-based modification extraction
│   │   ├── recipe_modifier.py   # Step 2: Fuzzy match + apply edits
│   │   ├── enhanced_recipe_generator.py  # Step 3: Build final EnhancedRecipe
│   │   ├── prompts.py           # LLM prompt templates and few-shot examples
│   │   └── __init__.py
│   ├── data/enhanced/           # Primary output directory for enhanced recipes
│   ├── scraper_v2.py            # AllRecipes scraper
│   └── test_pipeline.py        # Entry point for running the pipeline
├── docs/                        # Project documentation
├── pyproject.toml
└── .env                         # API keys (not committed)
```

## Conventions

- All data models live in `models.py` using Pydantic v2 `BaseModel`
- Pipeline steps are separate classes: `TweakExtractor`, `RecipeModifier`, `EnhancedRecipeGenerator`
- `LLMAnalysisPipeline` in `pipeline.py` composes all three steps
- LLM prompts are centralized in `prompts.py`, not scattered across modules
- Use `loguru` logger (`from loguru import logger`) for all logging — no `print()` statements
- Output filenames follow the pattern: `enhanced_<recipe_id>_<slugified-title>.json`
- Recipe JSON files in `data/` follow: `recipe_<id>_<slugified-title>.json`
- `test_pipeline.py` uses relative paths (`../data/`) so it must be run from `src/`
