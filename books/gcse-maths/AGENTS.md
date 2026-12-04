# AGENTS.md — GCSE Mathematics

Read the root and `books/AGENTS.md` first. AQA 8300, Pearson Edexcel 1MA1, OCR J560. Tiers
Foundation and Higher; profiles `higher` (default) and `foundation`.

- **Tag every tier against the AQA 8300 tier columns.** Where AQA is silent, take the
  Foundation-inclusive reading and note it in `sources.yaml`. Prefer a `<!-- tier:h -->` span
  for an in-page extension; the tier hook unlinks roadmap links to `H` pages in the Foundation
  profile.
- **References** are the DfE subject-content items (`N`, `A`, `R`, `G`, `P`, `S`), which AQA
  8300 also uses. `curriculum.yaml → coverage:` declares the ranges; a reference with no
  section fails the build.
- **Booklet** (`booklet/gcse-maths.yaml`): every board provides the same DfE-based sheets for
  2025–2027 (Ofqual, October 2024), so provision is the common set. No log tables:
  logarithms are not on the specification.
