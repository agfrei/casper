# Tech Stack

## Language & Runtime
- Python 3.13+
- Package manager: `uv`

## Key Libraries
- `openai` — LLM calls (GPT-3.5-turbo for extraction, GPT-4o-mini referenced in docs)
- `pydantic` v2 — data models and validation throughout the pipeline
- `python-dotenv` — environment variable loading
- `loguru` — logging
- `beautifulsoup4` + `lxml` + `requests` — web scraping
- `difflib.SequenceMatcher` — fuzzy string matching for recipe edits

## Environment
Requires a `.env` file in the project root:
```
OPENAI_API_KEY=your-key-here
```

## Common Commands

```bash
# Install dependencies
uv venv
source .venv/bin/activate
uv pip sync pyproject.toml

# Add a new dependency
uv add <package_name>

# Scrape recipes (optional)
uv run python src/scraper_v2.py

# Run pipeline — single recipe
cd src && uv run python test_pipeline.py single

# Run pipeline — all recipes
cd src && uv run python test_pipeline.py all
```

> Note: `test_pipeline.py` must be run from the `src/` directory due to relative data paths.

## Git Commits

This project enforces [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/). See `docs/conventional-commits.md` for the full guide.

Format: `<type>(<scope>): <subject>`

Common types: `feat`, `fix`, `refactor`, `docs`, `chore`
Scope is optional but recommended (e.g. `pipeline`, `models`, `prompts`).
