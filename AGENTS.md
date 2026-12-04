# AGENTS.md — repository instructions

**Open.Textbook**: interactive, static, backend-free textbooks sharing one engine.

## Where to look

A nested `AGENTS.md` is additive; the closest wins.

| If you are… | Read | Load |
|---|---|---|
| Writing or revising a chapter | `books/<id>/AGENTS.md`, `.agents/chapter-brief.md` | `.agents/skills/author-textbook-chapter/SKILL.md` |
| Writing in `maths-applied` — modelling, not a course | `books/maths-applied/AGENTS.md` | `.agents/skills/write-textbook-prose/SKILL.md` |
| Editing book content | `books/<id>/AGENTS.md` | `.agents/skills/write-textbook-prose/SKILL.md` |
| Writing a problem bank | `books/AGENTS.md`, `PROBLEMS.md` | `.agents/skills/build-practice-set/SKILL.md` |
| Building a figure | `assets/AGENTS.md`, `ideas.md` | `.agents/skills/build-guided-figure/SKILL.md`, `.agents/skills/modern-web-guidance/SKILL.md` |
| Editing a booklet | `BOOKLETS.md`, `books/AGENTS.md` | — |
| Changing the shell or the renderer | `engine/AGENTS.md`, `SHAPE.md` | `.agents/skills/modern-web-guidance/SKILL.md` |
| Theming and CSS | `assets/AGENTS.md`, `themes/` | `.agents/skills/modern-web-guidance/SKILL.md` |
| Verification and the test suite | `tests/AGENTS.md`, `scripts/check.sh` | `.agents/skills/verify-textbook-change/SKILL.md` |
| The deploy and DNS | `deploy/AGENTS.md`, `DEPLOY.md` | — |
| The research corpus | `research/AGENTS.md`, `research/pedagogy.md` | — |
| Adding a book | `SHAPE.md`, `books/AGENTS.md`, `collection.yaml` | — |
| Changing CI | `.github/AGENTS.md`, `scripts/check.sh` | — |
| Writing or running a study notebook | `notebooks/AGENTS.md` | — |

## The chapter formula

Every chapter runs an **interest** arc (trigger → maintain → emerge → invite) and a **memory**
arc (encode → retrieve → space → interleave); every page serves one or both. Evidence:
`research/pedagogy.md`.

- **P1 Teach first, then fade:** model → worked → partial → hint → independent; never open on
  an unguided task.
- **P2 A destination:** a chapter problem solvable by the end; low-stakes first contact
  (predict, estimate, notice, never fail); 2–3 `Progress check` returns; resolved on Review.
- **P3 Relevance is constructed by the learner, not announced.**
- **P4 Retrieve over gaps:** each *Practise with help* page opens with 1–2 closed-book recalls,
  with feedback.
- **P5 Interleave and make the learner choose the method:** "which method, and why?".
- **P6 Guide every investigation:** no sandboxes; **Predict → Test → Explain**, the reader
  writing the explanation.

Per chapter: one chapter problem, one learner-written relevance prompt, one guided
investigation, and a bespoke tool only where the application **is** the maths (`tools:` in
`curriculum.yaml`). Hooks, applications and tools are at most ~¼ of a chapter.

**Page contracts.** *Learn*: explicit teaching, one reasoning line per algebra line, a
`> **Watch out.**` common-error callout (state it, show the contrast, re-check), ≤1 guided
figure, refs in front matter. *Practise with help*: closed-book warm-up, then hint → next step
→ full working. *Practise*: 8–15 items, method-choice prompts later, Higher-only marked **H**,
answers in one collapsed block. *Review*: resolve the chapter problem, mixed practice, a
reflection.

**A theorem stated without proof needs a proof page.** Put `:::prove <slug>` on its own line
after the statement; it expands to a plain link (no script) into `books/proofs/`, whose
`AGENTS.md` owns the rest.

## Voice and language

The reader is 14–16, mixed attainment, often reading English as an additional language: the
mathematics should be the only difficulty (reading age 12–14). Calm, clear, encouraging; never
matey or salesy. Targets and procedure: `write-textbook-prose`.

- Active voice, short sentences (~15–20 words), one idea each; plain English, every term
  explained on first use; no slang, idioms or cultural references.
- No negative contractions (`cannot`, not `can't`); no shaming words (`obviously`, `clearly`,
  `simply`, `just`, `easy`).
- Board command words keep their exam meaning (`Work out`, `show that`, `explain`, `give a
  reason`, `describe`, `compare`, `estimate`, `solve`, `sketch`).
- `you` for the reader, `we` for reasoning together, never `one`. Frame mistakes kindly.
- UK English: `factorise`, `metre`, `0.5`, `£1.20`.
- Internal words never reach the reader: say `Learn`, `Practise with help`, `Practise`,
  `Warm-up: remember`, `Progress check`, the chapter problem; never DfE codes, `tier F`/`tier
  H`, `scaffold`, `hook`, `JSON` or `front matter`.

## Cross-cutting rules

- **Readable with scripting off.** Maths is MathML rendered at build time (KaTeX, pinned in
  `package.json`; `$…$`, `$$…$$`, `aligned`); prose is in the markup; scripts only enhance.
- **No colour in a page or a figure:** `fig-*`/`text-*` classes and `--tb-*` tokens only.
  A bundle (`themes/<id>.yaml`) owns surfaces and fonts for every book; a book owns only its
  subject tint (`book.yaml → theme`). Detail: `assets/AGENTS.md`.
- **Figures go through `assets/figures/kit.js`** (`SIZE`, `label()`, `scale()`), checked in
  CI; never `$...$` in runtime figure text. Author with the line-anchored `:::figure <slug>`;
  never edit generated files or nav lists.
- **Tier:** `F` = Foundation and Higher, `H` = Higher only (each book declares
  `book.yaml → tier_axis`). Higher-only pages carry `tier: H`; in-page extensions use
  `<!-- tier:h -->…<!-- /tier:h -->`.
- **Glossary:** define a term once on its strand page and link to it.
- **Web platform guidance** is pinned and teaches, it does not gate; query it before writing
  markup, CSS or client JS (`npm run guidance -- search "dialog light dismiss"`, then
  `retrieve <id>`). See `.agents/skills/modern-web-guidance/SKILL.md`.

## Definition of done

- the chapter index, every section's three pages and the Review exist, and
  `grep -rl 'scaffold:stub' books/<id>/docs/Chapter <n>/` prints nothing;
- `python -m textbook.verify books/<id>/problems/` reports `ok` for every file;
- `python -m textbook.lint` reports nothing for the book;
- both profile builds produce **no** `math-error` page;
- `python -m pytest tests/ -q` passes.

## Repository map

`SHAPE.md` has the full layout. A nested file stays beside what it governs.

| Path | Role |
|---|---|
| `AGENTS.md` | cross-cutting rules, routing and map |
| `SHAPE.md`, `.agents/chapter-brief.md`, `PROBLEMS.md`, `BOOKLETS.md`, `DEPLOY.md`, `DECISIONS.md`, `ideas.md`, `.agents/todo.md`, `collection.yaml`, `wrangler.jsonc` | shape, brief, banks, booklets, deploy, decisions, figure menu, work queue, collection, Worker |
| `engine/`, `engine/AGENTS.md`, `assets/`, `assets/AGENTS.md` | engine and design system, and their rules |
| `tools/`, `tools/AGENTS.md` | every non-Python check and measurement |
| `solvers/`, `solvers/AGENTS.md`, `solvers/ABI.md`, `solvers/otkd/AGENTS.md` | the numerical kernels, one ABI, the build |
| `themes/`, `books/`, `books/AGENTS.md`, `books/gcse-maths/AGENTS.md`, `books/a-level-maths/AGENTS.md`, `books/gcse-physics/AGENTS.md`, `books/a-level-physics/AGENTS.md`, `books/ie-jc-maths/AGENTS.md`, `books/ie-lc-maths/AGENTS.md`, `books/ie-lc-applied-maths/AGENTS.md`, `books/ie-lc-physics/AGENTS.md`, `books/proofs/AGENTS.md`, `books/numerical-methods/AGENTS.md`, `books/maths-applied/AGENTS.md` | bundles; the books and their rules |
| `notebooks/`, `notebooks/AGENTS.md` | marimo notebooks for learning the methods and the solver; own uv project |
| `research/`, `research/AGENTS.md`, `scripts/`, `scripts/AGENTS.md`, `tests/`, `tests/AGENTS.md`, `deploy/`, `deploy/AGENTS.md`, `.github/`, `.github/AGENTS.md`, `.claude/`, `.serena/` | corpus, shell, tests, deploy, CI |

## Build and verify

```bash
uv sync && npm install      # without Node, maths silently degrades to .math-error
scripts/check.sh            # everything CI enforces, in one call
python -m textbook.scaffold && python -m textbook.booklet && python -m textbook.portal
python -m textbook.lint && python -m textbook.verify
while read -r -a b; do python -m textbook.pipeline "${b[@]}"; done \
    < <(python -m textbook.plan --configs)   # both profiles, strict
grep -rl 'math-error' site --include='*.html'   # must print nothing: KaTeX errors exit 0
pytest tests/ -q
node tools/build.mjs && node tools/dist/cli.js help   # every Node check (tools/AGENTS.md)
scripts/preview-themes.sh   # every bundle x scheme, and the figure audits
```

Other entry points: `scripts/AGENTS.md`. Deploy: `DEPLOY.md`.

## Branches and releases

`dev` takes the whole gate and merges into `main`, which reruns it, tags
(`scripts/next-tag.sh`, `yy.<day of year>.<increment>`), releases and deploys. Release and
deploy require `refs/heads/main`; a workflow change is inert until it reaches `main`. Detail:
`.github/AGENTS.md`.

With no human present, leave a question rather than block on it. After two
independent-review rejections, stop and ask.

## Capturing work

**Anything you notice and do not fix now goes in `.agents/todo.md` before you finish** (an
unverified setting, a dead link, a false claim, a missing test). Each item: **what is wrong**
with measured evidence, **the fix**, a **`done means`** checklist. Next number; a ready-state
gate, when present, stays last; delete closed items; do not park work you should be doing.

## Toolchain

- `uv sync` (engine) and `npm install` (KaTeX, Pagefind, Playwright resolution: `tools/AGENTS.md`).
- `actionlint` runs shellcheck only when it is on `PATH` (CI, not locally): `mise use -g
  shellcheck@0.11.0`, then `command -v shellcheck`.
- `solvers/` needs Rust (pinned in `solvers/rust-toolchain.toml`); without it,
  `scripts/build-solvers.sh --verify` checks the committed wasm offline.
