# Validation notes

Private working copy. No production release or public licence has been approved.

## Local checks

- Clean Python 3.12 virtual environment with the pinned runtime and test dependencies. Dependency consistency checked with pip.
- Local MongoDB 7.0.26 on loopback. Seeding created three default templates and 90 questions across three frameworks. Repeating it added zero questions.
- Through Gunicorn and headless Chromium, a fictional faculty account registered, signed in, opened the bank, mapping, settings and template screens, generated a 50-mark paper, opened its editor and downloaded a PDF. This run used no remote accounts or real exam data.
- Automated regression cases cover quotas, shortages, mark totals, privacy of saved papers, authentication, explicit roles, password recovery, provider fallback, rendered templates and all three export paths. Run them with `python -m pytest -q`.
- Review the screenshots and two-page example in [assets](assets). The academic write-up is available as [PDF](academic/QEXORA.pdf) and [Word](academic/QEXORA.docx).

## Before a release

Confirm rotation of prior credentials with each provider. Test SMTP delivery, Google authorization, model availability and data handling with dedicated non-production accounts. Verify staging backup and restore, monitor authentication abuse and restrict access to trusted testers. Verify the hosting account’s available repository protections and a successful hosted CI run. Check licence permissions before any publication. No release tagging, DNS change or production cutover is included here.
