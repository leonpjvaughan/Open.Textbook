# AGENTS.md — the books

Each book owns its curriculum, content, banks, booklet data and provenance under
`books/<id>/`: `book.yaml`, `curriculum.yaml` (source of truth), `AGENTS.md`, `docs/`,
`problems/`, `booklet/`, `sources.yaml`. **Every book has its own `AGENTS.md`** (boards,
level axis, assessment, pitfalls) that names this file; `tests/test_agent_context.py` fails
otherwise.

## Tiers and references

- **`tier_axis` is ordered, lowest first, and may have more than two codes**: `F`/`H`
  England, `O`/`H` Ireland, `F`/`O`/`H` Leaving Certificate Mathematics; `{}` for a book with
  none. A build includes **every level at or below its own**, so `F` means "Foundation,
  Ordinary and Higher". A `tier_filter` naming neither a code nor `all`/`toggle` raises: never
  fall through to "include everything". Take the codes from the book; never assume `F`/`H`.
- Foundation drops `tier: H` pages; a plain link from an `F` page to an `H` page breaks the
  strict build — wrap it in `<!-- tier:h -->…<!-- /tier:h -->` or omit it.
- Verify every tier tag against the specification (the book's file names the document).
- **References are `refs:`** in front matter: DfE items (`A17`) for English books, NCCA
  learning outcomes or specification sections for Irish ones. Never print a ref in prose;
  `lint` rejects it.
- **A Unifying strand is not a strand of chapters** (Junior Cycle Mathematics, Leaving
  Certificate Physics): processes, delivered through the chapter formula and referenced from
  the sections that exercise it.

## Generated files

`books/<id>/docs/**` stubs, `docs/assets/stylesheets/book.css` and `CURRICULUM-MAP.md` are
generated: edit `book.yaml` or `curriculum.yaml` and run `python -m textbook.scaffold`. A stub
is rewritten only while it carries `<!-- scaffold:stub -->`; authored pages never contain it.

## Content

- The build checks links, maths and structure, **not** mathematical correctness: re-derive
  every answer and check worked-example arithmetic.
- `<details>` needs `markdown="1"` or its inner markdown renders literally, and a `<summary>`
  that names its content.
- **Define every symbol where the reader meets it** (`write-textbook-prose`).
- Two `$$…$$` blocks on consecutive lines are parsed as one: separate them with a blank line
  or use one `aligned` block. Other `$…$` traps: `engine/AGENTS.md`.
- Questions and answers come from the bank via `:::problems <bank>` and `:::answers <bank>`
  (or `<bank>#<id>`), never hand-written, so the reader sees what CI verified.

## Problem banks

`PROBLEMS.md` is the schema and states what the verifier can and cannot prove.

- **Single-quote every YAML string that contains maths**: double quotes turn `\a` and `\f`
  into control characters. **No multi-line quoted scalars.**
- Units, words, `%`, `£`, `p` and commas stay in `statement`, never in CAS fields.
- Declare assumptions (`symbols: {x: {real: true}}`), or valid steps such as
  `sqrt(x**2) -> x` are rejected.
- Write exact decimals (they are rationalised); rounding needs an interval check, not
  equality.
- Squaring or multiplying by a variable can add roots: use `implies` and check extraneous
  roots. Differentiating, integrating or substituting is `relation: apply` with the operation;
  never fake it as `equivalent`.
- **A check that cannot fail is not a check**: put the computation in `expression` and the
  claimed answer in `answer`.
- Markers are fence-aware: a `:::answers` or `:::figure` inside a code fence is left alone.
- **Physics** (`oracles: [sympy, units]`): the `units` kinds prove arithmetic and dimensions,
  **not physics** — a dimensionally consistent, absurd answer passes, so never present a
  passing bank as proof of the physics. Rounding uses `sigfigs` or `between` with a tolerance;
  an uncertainty declares its convention.

## Booklet data

`BOOKLETS.md` is the contract: one booklet per qualification and subject, from the board's own
document, never another board's sheet or memory. Edit `books/<id>/booklet/<subject>.yaml` and
run `python -m textbook.booklet`; `books/<id>/docs/assets/booklet/booklet.json` is generated.
No `booklet:` in `book.yaml`, no widget. Provision is per board and tier and hides what a board
does not provide, so a wrong tag is a content bug.
