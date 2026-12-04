# AGENTS.md — the test suite

`tests/` is the pytest suite CI runs over the engine, the banks, the collection shape and the
generated files. A test lives in the file named for the behaviour it owns (`test_<area>.py`);
`ls tests/` is the index.

- **Shared plumbing.** `conftest.py` holds fixtures that take `tmp_path` (`write` writes a
  file, making parents, and returns the path). `support.py` holds pure helpers
  (`problem_record`, `call_expressions`), imported as `from support import ...` (`tests/` is
  not a package). `layout_contract.py` and `rules.py` are checkers shared with tests;
  `fixtures/layouts/` holds one bad file per layout rule.
- **`browser` tests are deselected by default** (`addopts` in `pyproject.toml`). CI runs their
  substance in `scripts/preview-themes.sh` on `main` and the release PR; run them by hand with
  `uv run python -m pytest -m browser`.
- **`test_toolchain.py`** fails loudly when Node or `node_modules` is missing, rather than
  letting maths degrade to `.math-error`.
- **`test_agent_context.py`** fails when a path in the root routing table or map does not
  exist, a top-level directory is unmapped, or a rule document names a missing script.
  Update the map in the same change.

## Rules

- **Use `repo_root()`** from `textbook.book`; never guess the root from `__file__`.
- **Never write into the repository**; use `tmp_path`.
- **A test pins both halves of a pair** (hook order in `hooks/__init__.py` and
  `pipeline.MARKDOWN_HOOKS`; a generator and its committed bytes).
- **The suite proves the mathematics, not the method**: a correct answer by another route
  passes.
- **A helper is defined once**: a fixture in `conftest.py` if it takes `tmp_path`, a function
  in `support.py` if pure. Not duplicates, and not to be merged:
  `test_figures.figure_colour_literals` (JavaScript, a named colour only where a colour value
  belongs), `test_themes.colour_literals` (CSS or Python, comments stripped) and
  `test_pwa.function_body` (extracts a named function, balances nothing).
- **A module docstring says what the test protects and why.** For a book change, load
  `verify-textbook-change`.

Run: `uv run pytest tests/ -q`, or `scripts/check.sh` for the whole gate.
