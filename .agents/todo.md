# TODO

Working notes for the collection. One item per change. Items are ordered, not
dated: the first is next. This file is ours, not the reader's — the voice rules
in `AGENTS.md` do not apply here, but the engineering rules do.

**This file holds open items only.** Closed items are deleted (git history keeps their diagnosis). A new item goes at the next number, with its diagnosis, its fix and its own done-means. Open: 232, 233, 234, 235, 236, 237, 238, 239, 240, 241, 242, 243.

Accepted limitations live where the check that records them lives (`tests/test_verify_coverage.py`, `books/*/curriculum.yaml`), not here.

---

## 232 — otkd treats an `effort: force` actuator as a position drive

**What is wrong.** `config/topology.py:64` accepts `effort: position | force | torque`, and
`report.py:103` counts only `position` actuators, but `problem/compile.py:182-196` adds a driver
row `θ_actuator − site value` for **every** actuator. A model that declares a force actuator is
solved as if the joint were position-driven, and `check`'s count disagrees with the rows built.

**Fix.** Either reject `force`/`torque` at load (the schema advertises what is not built), or
compile a non-position actuator as an applied generalised force with no driver row. Rejecting is
the smaller, honest change until dynamics needs a force input.

**Done means**
- [ ] a model with `effort: force` either fails `otkd check` with a named error, or solves with
      one fewer row than the same model with `effort: position`
- [ ] a test in `solvers/otkd/tests/` pins that behaviour
- [ ] `docs/config-layer.md` and `docs/follow-ups.md` agree with it

## 233 — otkd dynamics applies body-frame inertia to world-frame ω

**What is wrong.** `problem/dynamics.py:114-121` and `:187-192` build `M = m JᵥᵀJᵥ + Jωᵀ I Jω`
with `Jω = [0 | W(q)]`, where `W(q)` maps quaternion rates to the **world-frame** angular velocity,
but `I` (`_inertia(numbers.inertia)`) is the tensor as given in the geometry file. The rotational
energy is `½ ωᵀ R I Rᵀ ω` in world frame; omitting `R` is exact only at the design orientation,
so a body that rotates far from it gets the wrong rotational inertia. The quarter car's
`energy` test cannot see it: the chassis only heaves (0° of rotation), each arm turns about one
fixed hinge axis (energy error at round-off), and the upright's error is 4.8e-4 J, 2.7e-6 of the
peak kinetic energy (S07 §4).

**Fix.** Use `R(q) I R(q)ᵀ` in both places (or use the body-frame map `ω_b = W_b(q) q̇` with `I`
unchanged), then re-emit the quarter-car kernel.

**Done means**
- [ ] a test rotates a single free body 90° about a non-principal axis and checks the kinetic
      energy against `½ ω_bᵀ I ω_b` computed independently
- [ ] `scripts/build-otkd.sh --check` passes after the re-emit, and `docs/dynamics.md` states the
      frame `I` is given in

## 234 — `actions/*` are pinned by major tag, against the CI rule

**What is wrong.** `.github/AGENTS.md` requires every action pinned to a commit SHA, but
`grep -rhoE 'uses: [^ ]+' .github/workflows` shows `actions/checkout@v7` (14 uses),
`actions/setup-node@v7` (7), `actions/download-artifact@v8` (2) and `actions/upload-artifact@v7` (1)
on mutable tags; only `astral-sh/setup-uv` and `dtolnay/rust-toolchain` are SHA-pinned.

**Fix.** Replace each tag with the commit SHA it resolves to (`gh api repos/actions/<name>/git/ref/tags/<tag>`),
keeping `# vN` beside it; Dependabot's `github-actions` entry keeps them current.

**Done means**
- [ ] the grep above prints no `@v` reference
- [ ] `actionlint` and the gate pass on the pull request

## 235 — the local gate cannot find Playwright without `PLAYWRIGHT_PATH`

**What is wrong.** `scripts/check.sh:97-98` resolves Playwright from `PLAYWRIGHT_PATH`, then a
hard-coded `/home/leon/.local/share/mise/installs/npm-playwright/latest/...`, which no longer exists
on this machine; the gate stops with "playwright is required for the browser checks". CI installs
`playwright@1.64.0` (`.github/workflows/verify.yml:543`), so a local run needs the same client and
its Chromium build (1248), which nothing provisions.

**Fix.** Replace the hard-coded path with one provisioning step shared with CI, e.g.
`scripts/playwright.sh` that installs the pinned client into an ignored directory
(`node_modules/.cache/playwright` or `var/playwright`) with `npx playwright install chromium`
and exports `PLAYWRIGHT_PATH`; have `check.sh` and the workflow call it.

**Done means**
- [ ] on a clean machine with Node, `scripts/check.sh` reaches the browser checks without any
      environment variable set
- [ ] no absolute home-directory path remains in `scripts/` or `tools/src/`
- [ ] CI and the local gate install the same Playwright version from one place

## 236 — two false claims on numerical-methods pages

**What is wrong.** Found while building `notebooks/methods/m02` and `m05`, which measure both.

- `docs/root/order-of-newton/index.md:172-175`: "a derivative with a relative error δ leaves an
  error of about √δ in the root". The iteration `x − f/((1+δ)f′)` keeps `f = 0` as its fixed
  point, so an inexact derivative slows Newton to linear (ratio `δ/(1+δ)`) without moving the
  root; M02 §2 measures this. What caps accuracy is the error in evaluating `f`, about
  `ε/|f′|` at a simple root.
- `docs/eigenvalue/shift-and-invert/index.md:136-139`: a shift on an eigenvalue gives "noise". In
  floating point the pivot is tiny rather than zero, the solve is huge but lies along the
  wanted eigenvector, and one normalised step gives it to working accuracy (Wilkinson's
  observation); M05 §3 measures a shift `1e-10` away converging in one step. Only an exactly
  zero pivot fails, and then the factorisation reports it.

**Fix.** Rewrite both passages to the measured behaviour, citing the notebooks' runs as the check.

**Done means**
- [ ] neither sentence remains; the replacements state the linear rate and the one-step
      convergence
- [ ] `python -m textbook.lint` is clean and the book builds without a `math-error`

## 237 — three ot-solve kernel defects found by the notebooks

**What is wrong.**
- `solvers/ot-solve/src/kernels/power.rs:99,134`: `D_ERROR = |angle − angle_exact|`, but an
  eigenvector has no sign, so a start whose component along `u₁` is negative (start angle 3.0)
  settles on `−u₁` and reports an error of π.
- `solvers/ot-solve/src/kernels/wave.rs:79-85`: the previous level is seeded with the initial
  displacement (`u⁻¹ = u⁰`), a first-order start; at Courant number 1 the leapfrog error is
  about 0.033 where a second-order start (`u¹ = u⁰ + ½ν²δ²u⁰`) gives about 7e-16 (M06 §5).
- `solvers/ot-solve/src/kernels/cg.rs:97-99`: the comment says a constant load "needs every
  mode"; a symmetric load excites only the symmetric half (31 of 62), so CG finishes in about
  `n/2` iterations (M04 §4).

**Fix.** Measure the angle error modulo π; start the wave with the second-order Taylor step;
correct the comment. Rebuild with `scripts/build-solvers.sh` and update the selftests.

**Done means**
- [ ] a power selftest from start angle 3.0 reports an error below its tolerance
- [ ] the wave selftest at Courant number 1 matches d'Alembert to rounding
- [ ] `scripts/build-solvers.sh --verify` and `node scripts/check-solvers.mjs` pass

## 238 — §1.2's camber has the wrong sign of change

**What is wrong.** `books/maths-applied/docs/Chapter 1/Section 1.2/Walkthrough/index.md:100`
writes `γ = γ₀ + (φ − φ₀)`. In the front view `x` is outboard (`mechanism.js`: `wc` at 0.76,
`lbj` at 0.72), and an anticlockwise upright rotation tips the top of the wheel inboard, which is
more negative camber, so the rule is `γ = γ₀ − (φ − φ₀)`. The table's magnitudes are right and
its direction is reversed: it gives −1.87° → +0.08° over −40…+40 mm; the correct curve runs
−0.13° → −2.08° (S02 §5). `mechanism.js:162` and `:327` implement the same sign, and
`assets/figures/kernel-camber.js:17,88-90` negates otkd's camber "into this book's convention",
although otkd's convention is the book's (`analysis/outputs.py:10`: positive with the top
outboard). The negation hides the disagreement instead of exposing it.

**Fix.** Subtract the spin in `pose()` (both places), drop the negation in `kernel-camber.js`, and
regenerate the §1.2 table, the camber prose ("does the top lean further out or in?"), the Review
answer and every figure that reads `pose().camber`. While there, decide whether the book's design
(`γ₀ = −1.0°`) or otkd's example (0° at rest, 2.03° change) is the chapter's reference corner;
the Review uses the first.

**Done means**
- [ ] a test compares `pose(θ).camber − pose(0).camber` with otkd's camber change over the sweep,
      same sign, within the front-view approximation (S02 measures 0.033°)
- [ ] `kernel-camber.js` plots otkd's camber unnegated and agrees with the page's curve
- [ ] the §1.2 table and the Review answer are regenerated from the corrected `pose()`

## 239 — §1.4 miscounts singular values and misreads a null vector

**What is wrong.** `Section 1.4/Deeper/singular-values/index.md:29-32` and the agreement panel in
`Section 1.4/Walkthrough/index.md:126` say the 3×2 Jacobian has three singular values
(1.415, 0.998, 0). A 3×2 matrix has two; the 0 is the third eigenvalue of `JJᵀ`. The table at
`Deeper/singular-values/index.md:62` and `Walkthrough/index.md:183-186` say a left null vector
with every entry non-zero means the equations conflict. A left null vector says the rows are
dependent, consistent or not; a conflict is `uᵀr ≠ 0` at the solution. S04 §5's counterexample:
at the toggle pose the left null vector touches all 21 rows, and Newton converges to 9e-13.

**Fix.** Say "two singular values, and a third direction in the output space that no input
reaches" (the left null space), and replace the pattern rule with the test `uᵀr`: zero means a
spare equation, non-zero means a conflict whose size is `|uᵀr|`.

**Done means**
- [ ] both pages state the count as `min(m, n)` singular values
- [ ] the null-vector table keys conflict to `uᵀr`, not to the pattern of `u`

## 240 — otkd solver defects found by the notebooks

**What is wrong.**
- `report.py:108-110` counts redundancy as singular values above `RANK_RTOL = 1e-10` used as an
  absolute threshold, while rank (`:101`, `rank_and_null(..., rtol=RANK_RTOL)`) and
  `docs/config-layer.md` §9 use it relative to the largest. A model in large units can disagree
  with itself.
- `solvers/least_squares.py:31-39` passes no `jac` to SciPy, which differences the residual:
  116 residual calls for `nfev` 5 on the two-leg corner (S03), ignoring the exact symbolic
  Jacobian. `:41-45` raises "least squares did not converge" whenever the residual exceeds 1e-8,
  including on a contradicted model where SciPy reports `ftol`/`xtol` satisfied: it converged to a
  non-zero floor, and the message points the wrong way.
- `analysis/analytic.py:199` clips `cc / radius` into [−1, 1], so past the toggle the closed-form
  front view returns a pose that does not assemble (tie rod 92 mm short at 1.5 rad, S02 §2)
  instead of failing.

**Fix.** Use the relative tolerance for redundancy; pass `jac=system.jacobian`; report
"converged to a residual floor of …, the rows conflict" when SciPy's status is 2–4 and the cost is
non-zero; raise when `|cc| > radius`.

**Done means**
- [ ] a test scales a model's units by 1e6 and gets the same rank and redundancy
- [ ] a test counts residual calls on the two-leg corner (≤ `nfev`)
- [ ] a test of a contradicted model checks the message names a conflict, not non-convergence
- [ ] a test past the toggle expects an error from `analytic`

## 241 — stale otkd bundle provenance and a wrong count in `wasm.md`

**What is wrong.** `books/maths-applied/docs/assets/data/otkd/models/double-wishbone/kernel/provenance.json:36`
records `study.yaml` as `584f2a46…`; the file hashes to `272c86f4…`, and
`double-wishbone-compliant` is stale the same way. Commit 279f52fb changed the studies and
updated `MANIFEST`/`SHA256SUMS` but not provenance, and no check compares them.
`solvers/otkd/docs/wasm.md:48` says CSE leaves "~7 000 operations"; `sympy.count_ops` on the
CSE'd residual and Jacobian gives 23 770, against the table's own 40 966 before (S08 §1).

**Fix.** Re-emit provenance for the stale models and add the digest comparison to
`scripts/build-otkd.sh --check`; correct the table from a measurement, naming the counter.

**Done means**
- [ ] `build-otkd.sh --check` fails when a provenance digest differs from its file, and passes
- [ ] `wasm.md` states the measured counts and how they were counted

## 242 — the notebooks reach into otkd's private names

**What is wrong.** S01 reads `_latex_names`, `_key` and `Problem._exprs` to show each row's LaTeX,
and S07 reads `dynamics._rotation`, `_omega_map` and `_inertia`. A rename in otkd breaks a
notebook with no otkd test failing. `otkd.solve` also refuses a dynamics study
(`solvers/sweep.py:70`, "needs at least one driver"), so a trajectory needs
`dynamics.integrate` or the CLI's private `_solve_dynamics`.

**Fix.** Add public `Problem.latex_rows()` and a public dynamics helper for the mass matrix and
angular-velocity map; make `otkd.solve` dispatch a dynamics study to the integrator.

**Done means**
- [ ] `grep -rn "\._[a-z]" notebooks/suspension` finds no otkd private access
- [ ] `otkd.solve` on `examples/quarter-car` returns a trajectory

## 243 — §1.5's tie-rod table is off by 180/π, and otkd's docs misstate the stiff limit

**What is wrong.** `books/maths-applied/docs/Chapter 1/Section 1.5/Walkthrough/index.md:183-189`
gives toe 0.540° at a tie-rod compliance of 10⁻⁶ m/N and calls the top rung (10⁻⁷) "the model's
own default". The committed export of that model
(`docs/assets/data/otkd/models/double-wishbone-compliant/out.js`, frame 40, θ = 0) has
toe 0.0094° and camber −0.0003°, and `examples/double-wishbone-compliant/geometry.yaml:20` sets
`compliance: {length: 1.0e-6}`. 0.0094 × 180/π = 0.539: the table looks converted from radians a
second time, and the default is the bottom rung, not the top. `solvers/otkd/docs/problem-mapping.md:197`
says the stiff limit `c → 0` "stays well conditioned"; S06 §4 measures the residual Jacobian's
condition number growing like `1/c`, and otkd refusing from `c = 10⁻¹¹`.

**Fix.** Regenerate the table from otkd at the three compliances, state which rung the model
uses, and rewrite the prose that rests on "half a degree". Replace the conditioning claim with
the measured behaviour: first-order convergence in `c` until `cond ∝ 1/c` stops it.

**Done means**
- [ ] a test in `tests/test_maths_applied_numbers.py` recomputes the table's toe and camber from
      the export and the solver
- [ ] `problem-mapping.md` states the measured conditioning, with the `c` where the solver stops
