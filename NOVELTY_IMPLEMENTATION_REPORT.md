# Proposed contributions

| ID | Implementation | Evidence |
|---|---|---|
| NOV-001 | evidence.py resolves aliases, generates up to 100 short phrases and compares normalized MiniLM vectors with skill names at cosine ≥0.65. Confirmation required. | test_evidence.py, benchmark.py and lexical/semantic probes |
| NOV-002 | engine.py assigns 3/2/1 points. Divide earned by available points. Rank by 75% coverage, 15% interests and 10% subject overlap with omitted terms renormalized. | test_catalog.py and equal-weight control |
| NOV-003 | Expand missing ancestors up to known skills and prioritize ready steps by stage, highest dependent weight and name. | Randomized prerequisite checks and flat-plan comparison |
| NOV-004 | server.py rebuilds every role after a revision. Completion and reversal update the plan. | test_server.py and browser_check.py |
| NOV-005 | static/app.js and assessment_pdf.py present contributing evidence, gaps and next tasks. | Browser inspection and PDF text assertions |

No claim of original research or measured learner benefit. Known advanced skills can waive prerequisites in the plan. Waivers cannot add score credit.
