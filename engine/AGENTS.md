# AGENTS.md — the shared engine

`textbook` is one package in a **src layout** under `engine/src/` (uv workspace member,
hatchling). It renders every book to static HTML, generates the docs tree and CSS, verifies
the banks and builds the landing page. Nothing here knows a subject. `SHAPE.md` has the
module map.

**Paths:** `book.repo_root()` walks up for `collection.yaml` (falling back to
`Path(__file__).resolve().parents[3]`); everything else resolves through `config.py` or
`Path(__file__).parent`.

## Rules

- **One renderer.** `pipeline.py` is the site; no MkDocs, no plugin system.
- **No colour in the engine.** Bundles apply it through `themes.css`.
- **Generated output is diffed.** `scaffold`, `booklet` and `portal` write committed files;
  `scripts/check.sh` regenerates and fails on a diff. A new generated file: teach
  `scaffold.py`, then extend `python -m textbook.plan --generated`.
- **The verifier proves algebra, not argument** (`PROBLEMS.md`). A general solution of an ODE
  or recurrence is verified by substitution (`checkodesol`, `rsolve`): the arbitrary constant
  makes its form non-unique. A new oracle: a module under
  `engine/src/textbook/verify/oracles/`, its name in `ORACLE_MODULES`, its kinds in
  `KIND_ORACLE` (`tests/test_verify_oracles.py` pins the table).

## Maths

- Markdown escapes `<`, `>`, `&` inside `$…$`; `hooks/maths.py` unescapes before KaTeX
  (`engine/src/textbook/js/katex-render.mjs`) — bypass it and maths breaks.
- A bad expression becomes `.math-error` and the build **still exits 0**: grep after every
  build.
- A raw `£` in an equation is a trap: use `\pounds` or keep currency outside maths. `aligned`
  works; do not reintroduce `latex2mathml`.

## Hooks

- Order is declared in `hooks/__init__.py` and `pipeline.MARKDOWN_HOOKS`: change both and add
  a case to `tests/test_render_hooks.py`.
- Never name a hook parameter `html` (it shadows the module). Resolve paths from
  `config.extra` through `textbook/config.py`, never `__file__`.
- Figure slugs come from `books/<id>/docs/assets/figures/*.js` and the shared
  `assets/figures/*.js`; filename = slug; an unknown `:::figure` slug fails the build, and
  `hooks/figures.py` raises when a book reuses a shared name. Only the `:::figure` directive
  injects the loader (not raw `<maths-figure>`); modules export `mount(el)`.
- `hooks/contents.py`: a page with more than five `h2`s gets a contents nav after its first
  paragraph; place it with `:::contents`, opt out with `:::no-contents`. `:::method-index`
  builds a letter-grouped `<details>` index from the page's own `h3`s, no script (styles
  `.method-index__*` in `extra.css`; tests in `tests/test_reference_books.py`).

## Page shell

`engine/src/textbook/templates/page.html` and `engine/src/textbook/css/`: check both schemes
and the preferences script. Its inline modules (phone drawer, current ToC section) are
enhancements; the page must stay whole with scripting off.
