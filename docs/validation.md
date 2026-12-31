# Validation notes

The checks below used synthetic examples. They do not certify a production deployment.

## Local checks

- Clean Python 3.12 virtual environment with the pinned runtime and test dependencies. Dependency consistency checked with pip.
- Local MongoDB 7.0.26 on loopback. Seeding created three default templates and 90 questions across three frameworks. Repeating it added zero questions.
- Through Gunicorn and headless Chromium, a fictional faculty account registered, signed in, opened the bank, mapping, settings and template screens, generated a 50-mark paper, opened its editor and downloaded a PDF. This run used no remote accounts or real exam data.
- Automated regression cases cover quotas, shortages, mark totals, privacy of saved papers, authentication, explicit roles, password recovery, provider fallback, rendered templates and all three export paths. Run them with `python -m pytest -q`.
- Review the screenshots and two-page example in [assets](assets). The academic write-up is available as [PDF](academic/QEXORA.pdf) and [Word](academic/QEXORA.docx).

## GitHub checks on 31 December 2026

The [first hosted validation](https://github.com/antoagnel/qexora-academic/actions/runs/52965182972) passed on Python 3.12. All 83 files matched the reviewed local snapshot at import. Dependabot alerts and security updates are enabled. Workflows default to read access and actions must use full commit IDs.

During private validation, GitHub saved the main branch rule without enforcing it. Use pull requests, resolve review conversations and wait for **Python 3.12 checks** before squash merging. Avoid direct pushes, force pushes and branch deletion on main. GitHub's native secret scanning, push protection, private vulnerability reporting and CodeQL controls were unavailable during private validation. See the [security policy](../SECURITY.md) for the local check and private reporting route.

## Before a release

Confirm rotation of prior credentials with each provider. Test SMTP delivery, Google authorization, model availability and data handling with dedicated non-production accounts. Verify staging backup and restore, monitor authentication abuse and restrict access to trusted testers. Verify the hosting account’s available repository protections and a successful hosted CI run. Check licence permissions before any publication. Verify the deployed revision and health endpoint after any change to hosting.
