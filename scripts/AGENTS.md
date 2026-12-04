# AGENTS.md — developer entry points

**`scripts/` is shell only**: it orchestrates Python and Node processes and branches on exit
codes. Node checks live in `tools/` (`node tools/dist/cli.js help`).

| Script | What it does |
|---|---|
| `scripts/check.sh` | **Everything CI enforces, in one call.** Run before pushing |
| `scripts/build-all.sh` | Every profile, `BUILD_JOBS` at a time (default 4), then the portal; one CI job, not a matrix row per profile |
| `scripts/preview-themes.sh` | Every bundle × scheme over three routes, plus both figure audits; `--built` uses the existing `site/` |
| `scripts/deploy.sh` | Build, guard and deploy (`DEPLOY.md`); `--built` deploys the existing `site/` |
| `scripts/check-contact.sh` | Follow the About page's contact URL signed out; `deploy.sh` runs it so a private repository fails the deploy, not the reader |
| `scripts/next-tag.sh` | Next release tag `yy.<day>.<increment>`, read from the GitHub API; `REPO` and `TZ` overridable for `tests/test_release.py` |
| `scripts/protect-main.sh` | Require the gate check on `main` (public repository or GitHub Pro); `--check` reports |
| `scripts/build-otkd.sh` | Build the `otkd` bundle into `books/maths-applied/docs/assets/data/otkd/`; `--verify` offline digests, `--check` rebuild and diff |
| `scripts/build-solvers.sh` | Build every `ot-solve` kernel into `assets/data/solvers/`; `--verify` offline digests, `--check` rebuild and fail on differing bytes; refuses a `rustc` other than the pinned channel |
| `scripts/check-solvers.mjs` | Replay each kernel's `selftest.json` against the wasm in Node |
| `scripts/fetch_sources.sh` | Fetch tracked primary sources into `research/sources/` |

## Rules

- **`scripts/check.sh` is the local mirror of CI**: change it whenever the CI steps change. It
  runs `node tools/build.mjs` first because compiled TypeScript is committed and diffed.
- **Executable, shellcheck-clean, every expansion quoted.** `actionlint` runs shellcheck only
  when it is on `PATH`; check `command -v shellcheck`.
