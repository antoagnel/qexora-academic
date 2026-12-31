# Local installation

Follow the [Windows or Linux quick start](../README.md#quick-start). Open a terminal in the repository root. Use Python 3.12 in a virtual environment. In PowerShell you can run `.\.venv\Scripts\python.exe` directly without changing your execution policy.

## Configuration

The initializer copies [.env.example](../.env.example) to a new ignored file and generates the secret locally. Existing environment variables override the file. Restart the server after any change.

| Setting | Purpose |
| --- | --- |
| SECRET_KEY | Required random signing key, at least 32 characters. Use a different secret in every environment. |
| MONGO_URI | Defaults to the local qexora_academic database. Use separate databases for testing and production. A database name in the URI takes priority. |
| MONGO_DB_NAME | If the URI has no database path, supply the exact existing demo database name here. This leaves the URI and authentication database unchanged. |
| PORT, DEBUG | Local port 5000 and debugging off by default. Never expose a debug server. |
| COOKIE_SECURE | Set true for HTTPS deployments. Render always uses secure cookies when RENDER_EXTERNAL_URL is present. Keep false for local HTTP. |
| GROQ_API_KEY, GROQ_MODEL | Optional primary mapping service. Verify the model is available on your provider account. |
| GEMINI_API_KEY, GEMINI_MODEL | Optional secondary service. Set both to use it. Use a model ID from the provider, without the models/ prefix. |
| GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET | Optional Google login. For local testing register http://127.0.0.1:5000/auth/google/callback with a separate test client. |
| MAIL_SERVER, MAIL_PORT, MAIL_USERNAME, MAIL_APP_PASSWORD | Optional STARTTLS mail. The defaults are smtp.gmail.com and port 587. Use a dedicated sender with an app password. Reset emails need working mail delivery. |

## First run

Use an empty database. The initializer does not contact MongoDB. The seed command creates missing default templates and inserts sample questions only for empty framework banks. It does not erase existing content. Start a new database if you need to reproduce the clean sample.

New accounts receive the faculty role. For a private installation, a trusted database operator can promote an already verified account by its exact database ID. The developer panel is limited to the superadmin role. Never infer a privileged role from an email address. Keep the app behind a trusted access boundary during validation.

If the app reports an insufficient pool, leave the subject blank for an unfiltered default template or use the exact subject saved in the bank. A template with a preset subject uses that value when the form is blank.
