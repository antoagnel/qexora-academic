# Hosting the QEXORA demo

[Open the demo](https://qexora.onrender.com) · [Configuration](setup.md) · [Security](../SECURITY.md)

The sign-in page is public. Use only fictional content in the shared demonstration bank. For real assessments, isolate institutions, restrict registration, limit authentication attempts and review access to the shared bank first.

## Render web service

1. Keep the existing service and hostname. Change its source to `antoagnel/qexora-academic` and branch to `main`. Keep the root directory at the repository root. Record the previous successful deployment for rollback.
2. Use Python 3.12. Build with `python -m pip install -r requirements.txt`. Start with the command after `web:` in the [Procfile](../Procfile). Do not run the seed script on deployment.
3. Keep secrets in the hosting dashboard. Provide a random signing key of at least 32 characters and a MongoDB URI. Include the database in the URI or set MONGO_DB_NAME separately. Rotate any previously exposed credentials with each provider. Avoid sending confidential material to third-party services.
4. Render sets `RENDER_EXTERNAL_URL`. The app uses this origin for Google callbacks, disables debug mode and requires secure cookies. The callback path is `/auth/google/callback`. Keep OAuth disabled unless the HTTPS callback and credentials are configured.
5. Check [process health](https://qexora.onrender.com/healthz) and confirm the deployed commit in Render. Render startup checks for a named database and read access using a fresh question ID. The health endpoint itself performs no database queries. Verify sign-in, generation and PDF export with synthetic data. If checks fail, roll back to the last working deploy on the same service and investigate before re-enabling deploys.

The GitHub validation job tests the code. It holds no deployment credentials. Render builds from the configured branch.

## Google sign-in for the hosted demo

In [Google Auth Platform → Clients](https://console.cloud.google.com/auth/clients), select the **Web application** whose client ID matches the Render setting `GOOGLE_CLIENT_ID`. Add the following entry under **Authorized redirect URIs** and save it.

```text
https://qexora.onrender.com/auth/google/callback
```

Use the exact HTTPS path without a trailing slash. An authorized JavaScript origin alone does not register a callback. Keep existing callbacks used by other deployments. If creating a dedicated web client, configure its matching ID and secret together in Render and redeploy. Never commit either value. If the OAuth audience is in testing, use an approved test account.

Verify **Continue with Google** from the [login page](https://qexora.onrender.com/auth/login), complete Google consent, and confirm the dashboard opens. Sign out and sign back in to check the same profile is used. A Google `redirect_uri_mismatch` error occurs before Flask receives a code. Compare the client and callback above with the Google console. The automated tests simulate the provider and cannot verify its registration.
