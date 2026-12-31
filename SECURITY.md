# Security policy

Report issues against the current main branch. The public demo is for fictional data only. Never enter private exam content, student details or production credentials.

Contact the repository owner privately using an agreed secure channel. Use GitHub private vulnerability reporting only if the repository offers it. Do not open an issue with credentials, exam data, personal information or sensitive logs.

Include the affected component, version, expected behaviour and observed impact using synthetic examples. If a credential was exposed, revoke it at its provider, replace it in the deployment secret store and review activity logs. Never paste the value into GitHub or chat.

Keep local secrets in an ignored .env file. Issue separate least-privilege credentials per environment. External mapping sends question text to a provider when configured. Do not enable it for restricted questions without approval. Use a separate database for each independent institution.

## Check before pushing

Run `python -m tools.check_secrets` from the repository root after installing the development dependencies and staging changes. It rejects tracked local environment files and key files. It also scans tracked working files for likely secrets without contacting credential providers. Only use placeholder values in `.env.example`.

The same check runs on pull requests to main and pushes to main. CI runs after upload and checks the current files only. Review every commit before pushing. If a real secret was committed, stop, revoke it and request private help with cleanup.
