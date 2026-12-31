# Contributing

Use a short-lived branch based on main and a dedicated test database. Follow the [setup guide](docs/setup.md). Keep prompts, screenshots and fixtures fictional. Avoid real exam material and customer credentials.

Before opening a pull request, run the following commands from the active virtual environment.

```bash
python -m pip check
python -m pytest -q
node --check static/js/main.js
```

Add a regression test for each fix. For changes to generation, include the template, expected question count, mark total and the expected shortage behaviour. For UI work, attach a screenshot with fictional data and describe the keyboard path. Report sensitive issues privately as outlined in [SECURITY.md](SECURITY.md).
