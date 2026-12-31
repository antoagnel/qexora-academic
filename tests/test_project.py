from pathlib import Path
import re
import pytest
from tools.init_env import initialize

ROOT = Path(__file__).resolve().parents[1]


def test_initializer_does_not_overwrite(tmp_path):
    (tmp_path / '.env.example').write_bytes((ROOT / '.env.example').read_bytes())
    initialize(tmp_path)
    first = (tmp_path / '.env').read_text()
    assert re.search(r'(?m)^SECRET_KEY=[a-f0-9]{64}$', first)
    with pytest.raises(FileExistsError):
        initialize(tmp_path)
    assert (tmp_path / '.env').read_text() == first


def test_markdown_links():
    for doc in [*ROOT.glob('*.md'), *ROOT.glob('docs/*.md')]:
        for href in re.findall(r'\]\(([^)]+)\)', doc.read_text(encoding='utf-8')):
            if '://' not in href:
                assert (doc.parent / href.split('#')[0]).exists(), (doc, href)


def test_template_compilation(app):
    for name in app.jinja_env.list_templates():
        app.jinja_env.get_template(name)
