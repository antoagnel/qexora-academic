# Contributing

Use a short-lived branch based on main and a dedicated test database. Follow the [setup guide](docs/setup.md). Keep prompts, screenshots and fixtures fictional. Avoid real exam material and customer credentials.

After staging changes and before pushing, run these checks in the active virtual environment. The secret check examines tracked files on disk. Review the staged diff as well, especially if you staged part of a file.

```bash
python -m pip check
python -m tools.check_secrets
python -m pytest -q
node --check static/js/main.js
```

Add a regression test for each fix. For changes to generation, include the template, expected question count, mark total and the expected shortage behaviour. For UI work, attach a screenshot with fictional data and describe the keyboard path. Report sensitive issues privately as outlined in [SECURITY.md](SECURITY.md).
