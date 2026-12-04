# TODO

Working notes for the collection. One item per change. Items are ordered, not
dated: the first is next. This file is ours, not the reader's — the voice rules
in `AGENTS.md` do not apply here, but the engineering rules do.

**This file holds open items only.** Closed items are deleted (git history keeps their diagnosis). A new item goes at the next number, with its diagnosis, its fix and its own done-means. Open: 232, 233, 234, 235, 236, 237.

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
`energy` test passes because its chassis barely rotates.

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

