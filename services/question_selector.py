"""Allocate integer difficulty quotas and construct a paper or an explicit error."""
import random
from collections import Counter
from decimal import Decimal, InvalidOperation
from extensions import mongo

LEVELS = ('easy', 'medium', 'hard')


class SelectionError(ValueError):
    """A faculty member can correct the bank or template and try again."""


def positive(value):
    if not isinstance(value, (int, str)) or not str(value).isascii() or not str(value).isdigit():
        raise SelectionError('Enter positive whole numbers for marks and question counts.')
    if len(str(value)) > 7 or int(value) < 1:
        raise SelectionError('Enter a positive count or mark value of at most seven digits.')
    return int(value)


def quotas(count, ratio):
    """Largest remainders, with ties resolved in LEVELS order."""
    if not isinstance(ratio, dict) or set(ratio) - set(LEVELS):
        raise SelectionError('Use easy, medium and hard percentages.')
    try:
        weights = [Decimal(str(ratio.get(level, 0))) for level in LEVELS]
        if any(not w.is_finite() or w < 0 or w > 1 for w in weights):
            raise InvalidOperation
        total = sum(weights)
        if abs(total - 1) > Decimal('0.000001'):
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        raise SelectionError('Difficulty percentages must be nonnegative and total 100%.') from None
    exact = [w * count / total for w in weights]
    sizes = [int(x) for x in exact]
    order = sorted(range(3), key=lambda i: sizes[i] - exact[i])
    for i in order[:count - sum(sizes)]:
        sizes[i] += 1
    return dict(zip(LEVELS, sizes))


def plan(template):
    sections = template.get('sections')
    if not isinstance(sections, list) or not sections:
        raise SelectionError('Add at least one section.')
    result, total = [], 0
    for i, section in enumerate(sections, 1):
        if not isinstance(section, dict):
            raise SelectionError('Invalid section format.')
        count = positive(section.get('num_questions'))
        marks = positive(section.get('marks_per_question'))
        total += count * marks
        result.append(({
            'section_name': str(section.get('section_name') or f'Section {i}'),
            'question_type': str(section.get('question_type', 'short')),
            'marks_per_question': marks,
        }, quotas(count, section.get('difficulty_ratio'))))
    if total != positive(template.get('total_marks', total)):
        raise SelectionError(f'Sections add up to {total} marks. Correct the template total.')
    return result


def select_questions_for_template(template, institution_type, subject=None):
    sections = plan(template)
    query = {'institution_type': institution_type}
    subject = (subject or template.get('subject') or '').strip()
    if subject:
        query['subject'] = subject
    needed = Counter()
    for _, quota in sections:
        needed.update(quota)
    pools = {level: [] for level in LEVELS}
    seen = set()
    for q in mongo.db.questions.find(query):
        # A single bank record may occur in only one section.
        key = str(q['_id'])
        if key not in seen and q.get('difficulty') in pools:
            pools[q['difficulty']].append(q)
            seen.add(key)
    shortages = [f'{level} needs {needed[level]}, available {len(pool)}'
                 for level, pool in pools.items() if len(pool) < needed[level]]
    if shortages:
        raise SelectionError('Insufficient questions. ' + '. '.join(shortages)
                             + '. Add questions or change your template or subject.')
    for pool in pools.values():
        random.shuffle(pool)
    result = []
    for section, quota in sections:
        questions = [pools[level].pop() for level, n in quota.items() for _ in range(n)]
        random.shuffle(questions)
        result.append({**section, 'questions': questions})
    return {
        'sections': result,
        'total_marks': sum(s['marks_per_question'] * len(s['questions']) for s in result),
        'analytics': _compute_analytics(result),
    }


def _compute_analytics(sections):
    questions = [q for section in sections for q in section['questions']]
    return {
        'total_questions': len(questions),
        'co_coverage': dict(Counter(q.get('co') or 'Unmapped' for q in questions)),
        'bl_distribution': dict(Counter(q.get('bl') or 'Unmapped' for q in questions)),
        'difficulty_distribution': {k: sum(q['difficulty'] == k for q in questions)
                                    for k in LEVELS},
    }
