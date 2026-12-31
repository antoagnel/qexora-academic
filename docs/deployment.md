# Private staging and deployment

This repository has no automatic deployment job. Do not point an existing Render service, DNS entry, Pages site or OAuth client at this copy.

## Staging checklist

1. Obtain separate deployment approval. Review reuse rights and confirm rotation of any previously exposed credentials. Set up a separate restricted test database.
2. For a Linux service, select Python 3.12 and install with `python -m pip install -r requirements.txt`. Set host-managed variables from [setup](setup.md), including a fresh signing key, a database name and secure cookies for HTTPS.
3. Use the [Procfile](../Procfile) command with Gunicorn and the application factory. Set debug off. Keep access restricted to trusted testers. The bank is shared by framework, and registration is available to visitors who can reach the app.
4. Run seeding explicitly only on the intended demo database. Never seed automatically on worker startup. Use a dedicated sender and OAuth client. Confirm the externally generated callback URL uses the correct HTTPS host behind the trusted proxy before enabling Google sign-in.
5. Test sign-in, reset, generation, the editor and PDF downloads. Verify logs omit credentials and private question content. Test rollback to the previous validated revision using the same isolated staging service.

## Release decisions

There is no public release, licence selection or production migration in this revision. Review authentication rate limits, access isolation, backup and restore, privacy obligations, and provider availability before enabling access outside the trusted evaluation group.
