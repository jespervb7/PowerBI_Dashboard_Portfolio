# AGENTS.md

Guidance for AI agents working in this repository.

## What this repo is

A Power BI dashboard portfolio. Each dashboard has:

- **Python data-prep scripts** that pull raw data, clean and structure it, and write combined CSV files.
- **A Power BI Project (PBIP/PBIR)** that loads those CSVs and holds the semantic model (TMDL) and report definition (PBIR JSON).
- **Documentation** explaining the dashboard, its data and its metrics.

Data sources include the owner's own Google Sheets, public datasets, anonymized real data and live connections. The combined CSVs are a stopgap: they will later be replaced by a self-hosted database, so keep the load step easy to swap out.

Agents mainly help with **data prep (Python)** and **documentation**. Changes to PBIP/PBIR files should be rare and only made when asked (see below).

## Repository layout

```
src/
  utils/                  # Shared, reusable Python code used by several dashboards
  <dashboard_name>/       # One folder per dashboard
    scripts/              # Data-prep scripts specific to this dashboard
    <Name>.pbip           # Power BI Project entry point
    <Name>.SemanticModel/ # TMDL model
    <Name>.Report/        # PBIR report definition
    README.md             # Dashboard documentation
pyproject.toml            # Python project and dependencies (uv)
README.md                 # Portfolio overview
```

- Use `snake_case` for dashboard folder names.
- If logic is needed by more than one dashboard, move it into `src/utils/` instead of copying it.
- Don't put code in `src/utils/` that only one dashboard uses.

## Data and secrets: hard rules

- **No data files go into git.** CSV, XLSX, Parquet, JSON data exports, database files and similar are all gitignored. Data lives on the owner's NAS.
- **File locations come from environment variables**, never from hard-coded absolute paths. Read paths with `os.environ` (fail with a clear error if a variable is missing) and build them with `pathlib`.
- Document every environment variable a script needs in that dashboard's README, and add it to `.env.example` with a placeholder value. Never commit `.env`.
- Google Sheets credentials (service-account JSON, OAuth tokens, API keys) are loaded from a path or value in an environment variable. Never commit them, print them, or paste them into docs.
- Don't put real names, emails, IDs or other personal data in code, docs, tests, or commit messages. Use synthetic examples.
- Power BI data source paths in the PBIP should use parameters pointing to the NAS location rather than hard-coded local paths.

## Python conventions

- Manage the environment with **uv**: `uv sync` to install, `uv add <pkg>` to add a dependency, `uv run <script>` to run. Don't use bare `pip install` or edit `requirements.txt`.
- Target the Python version pinned in `pyproject.toml`.
- Structure each script as: **extract** (read source) → **transform** (clean/reshape) → **load** (write output). Keep the load step in its own function so swapping CSV output for the future database only touches that function.
- Make scripts idempotent: running them twice produces the same output, overwriting rather than appending duplicates.
- Use type hints, docstrings on public functions, and `logging` instead of `print` for progress output.
- Give output columns clear, consistent names (`snake_case`) and explicit dtypes, especially dates and numeric fields, so Power BI infers types correctly.
- Validate inputs early: check for expected columns, and report duplicates and unexpected nulls rather than silently dropping rows.
- Prefer pandas (or the library already in use in the repo) over introducing new data frameworks.

## Automatic ruff checks

- **Git pre-commit hook** (`.pre-commit-config.yaml`): runs `ruff format` and `ruff check --fix` on staged Python files and blocks the commit if problems remain. Install it once per clone with `uv run python -m pre_commit install`. Never bypass it with `--no-verify`.
- **Claude Code hook** (`.claude/settings.json` → `.claude/hooks/ruff_post_edit.py`): after every Edit/Write of a Python file it formats and auto-fixes that file, then reports any remaining ruff findings back to the agent. Fix those findings before moving on.
- Agents without hook support must run `uv run ruff format <file>` and `uv run ruff check --fix <file>` themselves after editing Python files.

## Power BI (PBIP/PBIR)

- Only edit PBIP/PBIR/TMDL files when explicitly asked. Most model and report work is done by the owner in Power BI Desktop.
- When you do edit them, keep the JSON/TMDL valid and formatted the way Desktop writes it, and change only what was asked.
- Never commit `.pbi/localSettings.json`, `.pbi/cache.abf`, or other local cache files.
- If a Python change renames or retypes an output column, flag which Power Query steps, measures or visuals in the PBIP will be affected.

### When editing `.tmdl` files

These rules apply to every `*.tmdl` file, i.e. everything under `src/<dashboard_name>/<Name>.SemanticModel/definition/`.

- Only edit TMDL when explicitly asked, and change only the objects you were asked to change. Don't reorder, rename or reformat other objects.
- Indent with tabs, exactly as Power BI Desktop writes TMDL. Never mix in spaces.
- Never change or invent `lineageTag` values. Leave them off new objects; Desktop assigns them on the next save.
- Quote object names that contain spaces or special characters with single quotes (`'Sales Amount'`).
- Write descriptions as `///` comments directly above the object, not as separate properties.
- Give new columns an explicit `dataType` and new measures a `formatString`. Set `summarizeBy: none` on keys, IDs and other non-additive numeric columns.
- A column's `sourceColumn` must match the CSV/Python output column name exactly. If a Python change renames an output column, update or flag the matching `sourceColumn` and the table's Power Query (`partition`) step together.
- Data source paths in `expressions.tmdl` and partitions must use the NAS parameters, never hard-coded local paths.
- You can't validate TMDL by loading it. After editing, tell the owner to open the project in Power BI Desktop to confirm it loads.

### Tool-specific scoped instruction files

This `AGENTS.md` is the single source of truth. `.claude/rules/tmdl.md` (Claude Code) and `.github/instructions/tmdl.instructions.md` (GitHub Copilot) only scope the section above to `**/*.tmdl` and point back here. Change the rules here, not in those files.

## Documentation

Each dashboard's `README.md` should cover:

1. **Purpose**: the question the dashboard answers and who it is for.
2. **Data sources**: where the data comes from (Google Sheets, public dataset with link and license, anonymized source, live connection), without exposing private URLs or IDs.
3. **Pipeline**: which scripts to run, in what order, and which environment variables they need.
4. **Data model**: main tables, relationships and date-table behaviour.
5. **Key metrics**: important measures and how they are defined.
6. **Refresh**: how the data is updated. Be honest. Don't call data "live" if it comes from a static export.
7. **Known limitations** and assumptions.
8. **Screenshots**, only if they contain no private or personal data.

Keep the top-level `README.md` portfolio index up to date when a dashboard is added or renamed.

## Validation before finishing

- Run `uv run ruff format .` and `uv run ruff check .`. Ruff enforces PEP 8 (79-character code lines, 72-character docstrings and comments, PEP 8 naming), Google-style docstrings and type hints on all functions; fix findings rather than adding `noqa` comments.
- Run the scripts you changed with `uv run` when the required environment variables and data are available. If they aren't, say so instead of claiming the script works.
- Check that no data files, credentials, `.env` or cache files are staged (`git status`).
- Check that the docs match the code: script names, environment variables and output columns.
- Keep the diff focused. Don't reformat or touch unrelated files.
