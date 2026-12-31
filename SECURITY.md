# Security policy

The supported target is the current private main branch. This build is for trusted validation.

Contact the repository owner privately using an agreed secure channel. Use GitHub private vulnerability reporting only if the repository offers it. Do not open an issue with credentials, exam data, personal information or sensitive logs.

Include the affected component, version, expected behaviour and observed impact using synthetic examples. If a credential was exposed, revoke it at its provider, replace it in the deployment secret store and review activity logs. Never paste the value into GitHub or chat.

Keep local secrets in an ignored .env file. Issue separate least-privilege credentials per environment. External mapping sends question text to a provider when configured. Do not enable it for restricted questions without approval. Use a separate database for each independent institution.
