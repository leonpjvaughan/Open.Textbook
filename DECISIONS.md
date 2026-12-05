# Decisions

Architectural and product decisions still in force, newest first, with the constraint a
future change must respect. History is in git; open work in `.agents/todo.md`.

| Date | Decision | Constraint |
|---|---|---|
| 2026-11-28 | **The theme preview is a release gate, not a per-push check** | It runs on `main` and on pull requests into `main`; a pull request into `dev` skips it and `all checks` names the skip. A preview-only regression surfaces at the release PR at the latest; `scripts/check.sh` does not run it, `scripts/preview-themes.sh` does. |
| 2026-11-23 | **Layouts are pure geometry over one DOM** | Font family belongs to the colour bundle; size and measure to the layout. A parsed contract (`tests/test_layout_contract.py`) replaces testing every colour × layout pair, so a layout may never carry a colour. Layer order `palette, base, shell, layout, book, chrome` is declared once in `themes.css`; layers invert `!important`. |
| 2026-10-28 | **Correlation and regression are given, not hand-computed** | A-level tests interpretation of $r$ and the fitted line; banks still compute exact values to verify the given numbers. The derivation lives in `numerical-methods/averaging/regression/`. |
| 2026-10-26 | **Solvers live in `solvers/` under one ABI (`solvers/ABI.md`)** | `ot-solve` and `otkd` share a fixed `f64` arena, status codes, manifest and replayed selftests. CI rebuilds only to compare; the deploy ships committed bytes and installs no compiler. Simulated numbers are proved by kernel selftests, not `claim()`. |
| 2026-10-21 | **One disclaimer source (`engine/src/textbook/legal.py`)** | Shown on each book's About page, the home `:::disclaimer` and `/terms/` (with `/acknowledgements/` from `sources.yaml`). Keep the statutory carve-outs (`research/legal/disclaimer-and-terms.md`). |
| 2026-10-18 | **Books declare their own page structure and depth** | `book.yaml → section_pages` and `curriculum.yaml → deeper` drive scaffold, nav, URLs and lint with no per-book exemptions (`SHAPE.md`). |
| 2026-10-17 | **Figure arithmetic is declared in data (`claim()`), never parsed from prose** | `python -m textbook.working` proves each claim with exact rationals; prose formatting stays free. `tools readout` names undeclared figures. |
| 2026-10-16 | **The figure kit is a six-layer library; `assets/figures/` is shared** | No book may shadow a shared slug. `draggable()` throws without a keyboard control; `exercise()`/`practice()` claim internal consistency only, not CAS proof. |
| 2026-10-11 | **`sympy.stats` with explicit `approx` tolerance; no `scipy`** | Exact results without a heavy compiled dependency. Revisit only if an independent statistical oracle is required. |
| 2026-10-11 | **Background effects are opt-in and never CSS animations** | A CSS animation cannot idle-pause; only explicit render loops (canvas/WebGL) with reduced-motion and idle-pause are allowed. None ships (`tests/test_backgrounds.py`). |
| 2026-10-11 | **Every theme bundle is original (`original: true`)** | Authored in-repo with no third-party palette licence or attribution. Display font stacks are system fonts only, ending in a widely installed face. |
