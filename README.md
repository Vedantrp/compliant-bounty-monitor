# Compliant bounty monitor

This is a **read-only opportunity monitor**, not an autonomous earning bot. It is designed to surface changes to pages that you have personally confirmed are legitimate, in scope, and relevant to your skills.

It never:

- logs into a platform or stores credentials;
- tests, scans, attacks, or contacts a target;
- creates an account, accepts a program, submits a report, or requests payment;
- promises income or treats a listed bounty as earned money.

## Verified starting point (4 December 2026)

HackerOne is the only source currently cleared for monitoring:

- It pays bounties only for useful, valid reports; rewards are not guaranteed.
- India is supported for local INR bank transfers, with an explicit current exception for HDFC Bank.
- Payment requires identity verification, a payment method, and approved tax paperwork.
- Testing is allowed only within each program's written rules. Automated or AI-assisted testing remains the researcher's responsibility, and hazardous testing needs explicit written authorization.

Official references: [payment preferences](https://docs.hackerone.com/en/articles/8395720-payment-preferences), [community terms](https://www.hackerone.com/terms/community), and [hazardous-testing rules](https://docs.hackerone.com/en/articles/18671661-hazardous-testing).

## Run locally

```powershell
python monitor.py --sources sources.json
python monitor.py --sources sources.json --dry-run
```

The first run stores a local baseline in `data/state.json`. Later runs write a review queue to `data/review-queue.json` only when an approved source changes. Review every entry in a browser before acting.

## Add a source

Copy an item in `sources.json` only after manually checking all of these:

1. The page is an official platform or program page, and its own rules permit the intended activity.
2. It offers cash bounties rather than points, tokens, or a speculative promise.
3. The payout method is available to you in India and you can meet its tax/KYC requirements.
4. Monitoring the page via an infrequent, read-only request is permitted by the platform's terms/robots rules. If unclear, leave it disabled.

`enabled` is intentionally `false` by default. The monitor refuses to fetch a source marked `manual_review_required: false` or one that lacks a policy URL.

## Optional free cloud schedule

The included GitHub Actions workflow runs this repository's monitoring code once daily after you publish it to a repository and explicitly enable the source. Public repositories use standard GitHub-hosted Actions runners without minute charges, but GitHub may disable scheduled workflows after 60 days without repository activity. This is a workflow for this software project—not a general-purpose background worker—and must remain within GitHub's Actions terms.

Before deployment, you must approve connecting a GitHub account and making the repository public. The workflow has no secrets and makes only the same read-only requests as a local run.

## Current blockers to a first withdrawal

- No user-owned HackerOne account, identity verification, tax setup, or valid bounty has been provided.
- No program-specific written authorization has been reviewed.
- A valid, manually discovered report must be accepted and awarded before a payout receipt can exist.

Those are intentional requirements, not problems this tool can bypass.
