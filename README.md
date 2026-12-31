# QEXORA Academic

Build a mapped question bank, assemble an exam by difficulty, review outcome coverage and export a printable paper. QEXORA supports **Engineering**, **Arts & Science** and **School** assessments.

[Live demo](https://qexora.onrender.com) · [Sample paper (PDF)](docs/assets/sample-paper.pdf) · [Faculty guide](docs/faculty.md) · [Setup](docs/setup.md) · [Architecture](docs/architecture.md) · [Deployment](docs/deployment.md)

![Paper editor showing a 50-mark Data Structures assessment with two sections](docs/assets/editor.png)

## Try a 50-mark paper

1. Sign in and select **Engineering** on the dashboard.
2. Open **Generate Paper** and choose **Engineering – Internal Assessment**. Enter **Data Structures** as the subject.
3. Preview the ten two-mark and five six-mark questions. Review the mapping and edit the layout before exporting the PDF.

The [Render demo](https://qexora.onrender.com) opens at sign-in and may take a minute to wake up. Use fictional examples only. The question bank is shared by framework. To review the output without signing in, open the sample PDF above.

## Quick start

Install Python 3.12, Git and a local MongoDB server. Start MongoDB on port 27017. The commands below create a private local configuration on a **fresh clone**. Keep an existing `.env` if you already have one.

### Windows PowerShell

```powershell
git clone https://github.com/antoagnel/qexora-academic.git
cd qexora-academic
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m tools.init_env
.\.venv\Scripts\python.exe seed_db.py
.\.venv\Scripts\python.exe app.py
```

### Linux and macOS

```bash
git clone https://github.com/antoagnel/qexora-academic.git
cd qexora-academic
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m tools.init_env
python seed_db.py
python app.py
```

Open [localhost:5000](http://127.0.0.1:5000) and register. Local password sign-in and keyword suggestions work without external accounts. Use a dedicated test database. Never copy production keys or data.

## What the examples contain

| Framework | Example bank | Default paper | Mapping fields |
| --- | ---: | ---: | --- |
| Engineering | 30 questions | 50 marks | Course outcome, Bloom’s level, knowledge category and performance indicator |
| Arts & Science | 30 questions | 75 marks | Course, programme and programme-specific outcomes |
| School | 30 questions | 25 marks | Chapter and learning outcome |

There are 90 sample questions and three default exam structures. A second seed run skips frameworks with existing questions. Paper, question bank and editor exports are three separate PDF operations.

![Generated question paper with course outcome counts and section marks](docs/assets/preview.png)

## How it works

```mermaid
flowchart TD
    A[Faculty question bank] --> B{Suggest mappings?}
    B -->|Yes| C[Provider or local keyword rules]
    B -->|No| D[Faculty review]
    C --> D
    D --> E[Saved questions]
    F[Template and subject] --> G{Enough eligible questions?}
    E --> G
    G -->|No| H[Show missing counts]
    H --> A
    G -->|Yes| I[Select and save paper]
    I --> J[Inspect coverage]
    I --> K[Edit layout and export PDF]
```

The selector uses integer difficulty quotas and never repeats the same record in one paper. If the bank is too small, it reports the shortage before saving. Outcome counts describe the selected questions. They cannot determine student attainment or guarantee syllabus coverage.

## Repository guide

| Location | Purpose |
| --- | --- |
| [app.py](app.py), [config.py](config.py) | Flask application factory and runtime settings |
| [models](models), [routes](routes), [services](services) | MongoDB records, request handlers, selection, mapping and PDF generation |
| [templates](templates), [static](static) | Jinja views, CSS and JavaScript |
| [tests](tests) | Synthetic fixtures and regression tests |
| [Academic report (PDF)](docs/academic/QEXORA.pdf) and [Word edition](docs/academic/QEXORA.docx) | Design, evidence, limitations and references |
| [Validation notes](docs/validation.md) | Local checks and outstanding release decisions |

## Tests and troubleshooting

From the activated virtual environment, run `python -m pytest -q` and `python -m pip check`. Tests use an isolated database substitute and mocked providers.

- **Database connection fails** — check that MongoDB is running and a database name is set in the URI or via `MONGO_DB_NAME`.
- **No templates appear** — check the database and run `python seed_db.py` in the same environment.
- **Shortage reported** — check the exact subject spelling, adjust the difficulty mix or add questions at the missing level.
- **Secret key missing** — run `python -m tools.init_env` once or configure a unique deployment secret.

See [Contributing](CONTRIBUTING.md), [Security](SECURITY.md) and [Changes](CHANGELOG.md). No open-source licence has been granted.
