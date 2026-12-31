# Architecture and data flow

[Diagram](../README.md#how-it-works) · [Selection implementation](../services/question_selector.py) · [Regression tests](../tests/test_generation.py)

The Flask factory initializes PyMongo, Flask-Login, Bcrypt, Flask-Mail and form protection. Requests enter through blueprints. Jinja serves pages, while the editor and bulk mapping tools also submit JSON.

| Collection | Stored data | Boundary |
| --- | --- | --- |
| users | Profile, role, password hash, optional provider identity and temporary reset challenge | Individual accounts. Only superadmins manage roles. |
| questions | Prompt, subject, unit, difficulty and institution-specific mappings | A shared question bank per framework |
| templates | Section rules, weights and mark totals | Default and custom structures for the selected framework |
| question_papers | Snapshot of questions, counts, owner and optional editor blocks | Author-specific previews and edits |

## Generation

1. Validate positive integer marks and counts. Reject a mismatch between section totals and the declared maximum.
2. Multiply section weights by question count, take whole places and allocate leftover places by largest fractional remainder. Break ties in easy, medium, hard order.
3. Filter by institution type and optional subject. Count the required records by difficulty across all sections. A shortage stops generation before a write.
4. Shuffle each pool and draw without replacement by record ID. The template determines marks. Similar wording in different records still requires human review.
5. Save the snapshot and count outcomes and Bloom’s levels, including unmapped questions. A layout edit does not recompute academic counts.

Groq and Gemini are optional. A provider request sends the question and framework to that provider. Keep both integrations off for confidential material unless approved for that use. A local keyword fallback is available. The selector does not send the question bank to a provider.

The PDF services render the saved paper, a bank listing or edited blocks. The root index.html describes the project separately from the Flask application.
