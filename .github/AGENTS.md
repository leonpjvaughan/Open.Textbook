# AGENTS.md — CI

`workflows/verify.yml` is the gate (generated files, banks, voice, tests, both tier builds, no
`math-error`, drift, actionlint), then release and deploy on `main`. `workflows/rollback.yml`
is manual and restores an earlier Worker version; never cancel it in flight.
`dependabot.yml` updates dependencies. Change `verify.yml` and `scripts/check.sh` together,
landed through `dev`.

## Branches

- **`dev` verifies; `main` releases and deploys.** Release and deploy require
  `refs/heads/main`, so they are skipped elsewhere by construction. A workflow change is inert
  until it reaches `main`, and pushing `verify.yml` to `main` deploys.
- **`preview` is a release gate**: it runs on a push or `workflow_dispatch` on `main` and on a
  pull request into `main`; a pull request into `dev` skips it and the gate names the skip, so
  "not run" is never read as "passed". `scripts/check.sh` does not run it: run
  `scripts/preview-themes.sh` before merging anything touching a figure, theme or stylesheet.
- **The full otkd validation is `main`-only** (`otkd tests`, `otkd kernels`, `otkd bundle`);
  a branch runs `otkd (dev)`. All are path-gated on `solvers/otkd/` and
  `scripts/build-otkd.sh`, print the skip, and a skipped job is green. The gate requires the
  set for the ref.

## Rules

- **Three minutes is the budget for a default-path check.** Fix a slow one: build profiles in
  parallel, run checks concurrently, wait for a figure to mount rather than a fixed delay. The
  gate stays under ten minutes with the browser job; quote a `main` run for its clock, never a
  pull request into `dev`.
- **Never parallelise a figure audit internally**: at two workers slugs fail with "Execution
  context was destroyed" and pass alone, so `--jobs` stays 1.
- **Adding a book edits no workflow**: the matrix is `python -m textbook.plan
  --github-matrix`.
- **Build once, reuse the artefact.** `build every profile` uploads `site/`; the preview runs
  `scripts/preview-themes.sh --built` and the deploy `scripts/deploy.sh --built` on it. The
  deploy restamps only the root with the release tag.
- **CI builds a vendored binary only to prove it.** `--check` jobs rebuild and fail on
  differing bytes; nothing CI builds ships. `--verify` is the offline check. The otkd bundle
  check allows a float token to differ by at most `1e-12` relative; integers, signs and counts
  must match.
- **Pin every action to a commit SHA**, with the version in a comment. Keep the top-of-file
  branch-policy note.
- **Hosted runners**: `runs-on: ubuntu-latest` is written in the file, not a variable;
  `deploy/runner/README.md` records the self-hosted switch.
- **`actionlint` runs shellcheck only when it is on `PATH`** (CI, not locally): check
  `command -v shellcheck` or a workflow error passes locally and fails `lint workflows`.
