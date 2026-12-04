# AGENTS.md — Junior Cycle Mathematics

Read the root and `books/AGENTS.md` first. **Junior Cycle Mathematics**, examined by the SEC at
`O`/`H` (Ordinary and Higher) only.

- **No Foundation level**: `O` is the lowest code. Do not add an `F`.
- **`refs:` name the learning outcome** (`AF.1`, `SP.4`); copy it from `curriculum.yaml`,
  never invent one.
- **A chapter is 3–7 sections**; the section is the unit.
- **Geometry is four chapters**: theorems, further theorems, constructions, transformations.
- **Proof is content.** Chapter 20 holds the theorems and constructions; an unproved result
  carries `:::prove <slug>` (slugs: `books/proofs/proofs.yaml`).
- **The reader is 12–14.** Never let a symbol appear before the idea it stands for.
- **The author chooses the chapter problem** where `curriculum.yaml` has no `anchor`: set it on
  the index, return to it in each `Progress check`, resolve it on the Review.
- **`oracles: [sympy]`**: a bank needing `structured` or `sigfigs` declares `units` at bank
  level, not in `book.yaml`.
- **A practice bank holds 8–12 problems**; a Review bank may be longer.
