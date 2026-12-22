# HARDENING

- **Current:** Prototype (audit 2026-12-22)
- **Target:** Demo-grade

Standard: PortLev Engineering Standard v1.5 (master in YGK13/learn-portlev). A public course: Markdown lessons and a static site. No server, no accounts, no data collection beyond Vercel Web Analytics.

| Rule | Evidence |
|---|---|
| S1 | Pattern scan of every branch's history on 2026-12-22 found no API keys or tokens (`sk-ant-`, GitHub, Vercel, AWS) |
| S2 | No model calls from the site |
| R9 | This file names the standard version |
| L1-L2 | `docs/LANGUAGE.md`, a draft pending Yuri's approval |
| W11 | No step needs Yuri |
| V3 | `python3 -I tests/test_examples.py` and `scripts/check_links.py` |
| S3, S4, S6 | No routes or webhooks |

## What blocks Demo-grade
- S5: the site sets no security headers. A CSP needs hashes for Starlight's inline scripts and has to be tried on a preview.
- V1: no typecheck. L3 and L9 are not written. CI is off while GitHub Actions is off.

## Open: dependencies

2026-12-22: `npm audit --omit=dev` in `site/` reports 14 vulnerabilities (1 critical in astro, an XSS in server-side attribute spreading; this site is static and takes no user input). Clearing them needs `npm audit fix` and, for astro and sharp, a major upgrade with a visual check. Not done in this PR.

## Open for Yuri
- The README says MIT, but there is no LICENSE file. Pick the copyright holder (Yuri Kruman or Grand Kru Ventures) and add it.
- Which Vercel project serves learn.portlev.com? `site/astro.config.mjs` claims that host and YGK13/learn-portlev also uses it.
- Is the founding cohort still open at $2,500? The site says it is live.
- The comparison table in `cohort.md` states other providers' prices with no source.
