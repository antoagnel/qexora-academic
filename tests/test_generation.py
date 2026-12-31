import pytest
from io import BytesIO

from pypdf import PdfReader
from seed_db import seed
from services.question_selector import SelectionError, quotas, select_questions_for_template


def section(n):
    return {'num_questions': n, 'marks_per_question': 2,
            'difficulty_ratio': {'easy': 0, 'medium': 0, 'hard': 1}}


def test_zero_means_zero(db):
    for level in ['easy', 'medium', 'hard', 'hard', 'hard']:
        db.questions.insert_one(dict(institution_type='engineering', difficulty=level,
                                     co='CO1', bl='apply'))
    result = select_questions_for_template({'sections': [section(1), section(2)]}, 'engineering')
    rows = [q for s in result['sections'] for q in s['questions']]
    assert len({q['_id'] for q in rows}) == 3
    assert all(q['difficulty'] == 'hard' for q in rows)
    assert result['total_marks'] == 6
    assert result['analytics']['co_coverage'] == {'CO1': 3}
    assert result['analytics']['bl_distribution'] == {'apply': 3}


def test_rounding_is_stable():
    for n in range(1, 101):
        result = quotas(n, {'easy': 0.5, 'medium': 0.5, 'hard': 0})
        assert result == {'easy': (n + 1) // 2, 'medium': n // 2, 'hard': 0}


@pytest.mark.parametrize('ratio', [{}, {'easy': -1, 'medium': 2}, {'easy': 0.5},
                                    {'hard': 'NaN'}, {'other': 1}, None])
def test_invalid_ratios(ratio):
    with pytest.raises(SelectionError):
        quotas(3, ratio)


def test_shortage_is_not_saved(faculty, db):
    for i in range(5):
        db.questions.insert_one({'institution_type': 'engineering', 'difficulty': 'hard'})
    template_id = db.templates.insert_one(dict(institution_type='engineering',
        name='Example', total_marks=12, sections=[section(6)])).inserted_id
    response = faculty.post('/generate/generate', data={'template_id': str(template_id)},
                            follow_redirects=True)
    assert b'hard needs 6, available 5' in response.data
    assert db.question_papers.count_documents({}) == 0


def test_marks_check(db):
    with pytest.raises(SelectionError, match='6 marks'):
        select_questions_for_template({'total_marks': 10, 'sections': [section(3)]}, 'school')


def test_reseed_and_generate_all_frameworks(db):
    seed()
    seed()
    assert db.templates.count_documents({}) == 3
    assert db.questions.count_documents({}) == 90
    for template in db.templates.find():
        kind = template['institution_type']
        assert db.questions.count_documents({'institution_type': kind}) == 30
        paper = select_questions_for_template(template, kind)
        assert paper['total_marks'] == template['total_marks']
        assert all(q['institution_type'] == kind for s in paper['sections'] for q in s['questions'])


def test_preview_editor_and_pdf_files(faculty, db):
    seed()
    template = db.templates.find_one({'institution_type': 'engineering'})
    result = faculty.post('/generate/generate', data={
        'template_id': str(template['_id']), 'title': 'Sample Paper', 'subject': 'Data Structures'})
    assert '/preview/' in result.location
    paper = db.question_papers.find_one()
    ident = str(paper['_id'])
    assert paper['total_marks'] == 50
    assert len({q['_id'] for s in paper['sections'] for q in s['questions']}) == 15
    assert faculty.get(result.location).status_code == 200
    assert faculty.get('/editor/' + ident).status_code == 200
    blocks = [{'type': 'text', 'content': 'Example text', 'text': 'Example text'}]
    assert faculty.post('/editor/save/' + ident, json={'blocks': blocks}).json['saved'] == 1
    for res in [faculty.get('/questions/export/pdf'),
                faculty.get(f'/generate/export/{ident}/pdf'),
                faculty.post(f'/editor/export/{ident}/pdf', json={'blocks': blocks})]:
        assert res.status_code == 200 and res.mimetype == 'application/pdf'
        assert PdfReader(BytesIO(res.data)).pages[0].extract_text().strip()


def test_paper_is_private(faculty, db):
    other = db.question_papers.insert_one({'created_by': 'someone-else'}).inserted_id
    assert faculty.get(f'/generate/preview/{other}').status_code == 302
    assert faculty.post(f'/editor/save/{other}', json={'blocks': []}).status_code == 404
    faculty.post(f'/generate/delete/{other}')
    assert db.question_papers.count_documents({}) == 1


def test_selected_question_export(faculty, db):
    rows = [dict(institution_type='engineering', difficulty='easy',
                 subject='Sample', text=label, marks=2)
            for label in ('Alpha item', 'Beta item', 'Gamma item')]
    first, second, _ = db.questions.insert_many(rows).inserted_ids
    page = faculty.get('/questions/')
    assert b'id="selectedPdf" action="/questions/export/pdf" method="get"' in page.data
    response = faculty.get('/questions/export/pdf', query_string={'ids': f'{first},{second}'})
    assert response.mimetype == 'application/pdf'
    content = ''.join(page.extract_text() for page in PdfReader(BytesIO(response.data)).pages)
    assert 'Alpha item' in content and 'Beta item' in content
    assert 'Gamma item' not in content
