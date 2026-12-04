# AGENTS.md — deployment and DNS

`DEPLOY.md` is the runbook (credentials, domain, rollback, checking a deploy): read it before
`scripts/deploy.sh`. `wrangler.jsonc` declares the Worker serving `site/`.

| Path | What it is |
|---|---|
| `deploy/dns/open-textbook.org.zone` | Importable BIND zone: the source of the DNS records |
| `deploy/dns/open-textbook.org.caa.zone` | CAA records, separate so they re-import alone |
| `deploy/dns/open-textbook.org.exported.txt`, `deploy/dns/open-textbook.org.exported2.txt` | Cloudflare exports proving each import matched |
| `deploy/runner/` | The idle self-hosted runner and how to switch CI back to it (`deploy/runner/README.md`) |

- **The zone is the source, the exports are evidence.** Edit the zone, re-import, record a new
  export. Never hand-edit an export. `tests/test_deploy.py` pins the zone, CAA and rollback.
- **Release and deploy run from `main` only** (`.github/AGENTS.md`).
- **Credentials never enter the repository**: `.env` (git-ignored) locally, repository secrets
  in CI.
