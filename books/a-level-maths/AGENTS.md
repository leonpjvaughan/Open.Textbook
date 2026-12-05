# AGENTS.md — A-level Mathematics

Read the root and `books/AGENTS.md` first. AQA 7357, Pearson Edexcel 9MA0, OCR H230/H240. No
tier axis; one profile, `a-level`.

## No tier axis

- `book.yaml → tier_axis` is `{}` and stays empty; no section or page carries `tier:`.
- Never write "Foundation", "Higher", "tier F" or "tier H": the A-level reader must never meet
  the GCSE tier vocabulary.
- Progression is **AS (Year 1) versus the full A level (Year 2)**, recorded as `year: 1|2`, a
  planning aid the scaffold does not read. A Year 2 section may assume Year 1.

## Papers

Three linear papers, each 2 hours, 100 marks, 33⅓%. AQA 7357: Pure; Pure + Mechanics (J,
P–S); Pure + Statistics (K–O). Edexcel 9MA0: Pure 1; Pure 2; Statistics and Mechanics. OCR
H240: Pure; Pure + Statistics; Pure + Mechanics. AQA and OCR swap the applied papers; Edexcel
puts both on Paper 3, where pure is assumed. Pure may be examined on the applied papers.
Vectors are Pure on Edexcel and OCR and sit with mechanics on AQA. A section that leans on a
board's paper order says so or stays board-neutral.

Assessment objectives are identical across boards: **AO1 50%, AO2 25%, AO3 25%**; AO2 is where
proof and reasoning live. The **Large Data Set** is board-specific: keep statistics chapters
**LDS-agnostic** until the board's own document is retrieved and recorded, and never invent a
dataset name.

## Curriculum

References are the DfE strand letter and item number from *Mathematics: AS and A level
content* (DFE-00706-2014); the strand list (A–S, `OT1`–`OT3`) is in `curriculum.yaml`.
`coverage:` declares the item counts the scaffold checks. There is no optional content (the
DfE content "represents 100% of the content"), so a coverage gap is a defect.

## Problem banks

The `sympy` kinds in `PROBLEMS.md` cover calculus and statistics. Particular to A level:

- **Indefinite integrals are free in the constant**: verify by differentiation. `dsolve` and
  `rsolve` verify by substitution or against an initial condition.
- **Set answers are sets** (`Interval`, `Union`, `Complement`); a closed end where the chain
  was open must fail. A `ConditionSet` is *unknown*, not wrong.
- **Name the statistics convention**: `std`, `variance`, `quartile1`, `quartile3`, `iqr` and
  `percentile` need `convention:`.
- **Trapezium rule, Newton–Raphson and normal probabilities are `approx`** with a stated
  tolerance.
- Proof structure, method choice, "show that" reasoning, graph reading, modelling assumptions,
  sampling critique and data-cleaning judgement are human review.

## Booklet

`booklet/a-level-maths.yaml` transcribes each board's own exam-room document, recorded in
`sources.yaml`. DfE **Appendix B** (formulae to recall) is the `know` group, common to all
boards; the board's booklet is what is `given`.
