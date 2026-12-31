# Implementation

FastAPI serves six browser views using plain JS, CSS and an original SVG. No separate frontend build is needed. The service uses PyMuPDF and python-docx for text, deterministic heading and alias rules for section and skill recognition, ONNX MiniLM for semantic suggestions, Python graphlib for cycle detection and a priority-aware topological walk for the curriculum. ReportLab builds the PDF in memory. MongoDB Atlas replaces SQLite.

roles.csv and skills.csv are original educational examples for ten roles and 60 skills. Files use pipe-separated columns and semicolon-separated lists. Durations are planning estimates. These are not official employer requirements or verified O*NET or ESCO mappings. External study pages may change. Keep human review of ambiguous, negated and related phrases. English only. No OCR.

Model source https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 (Apache-2.0). See prepare_model.py for pinned revision and integrity checks. Review PyMuPDF AGPL/commercial terms and other third-party notices before redistribution. No third-party binaries or weights are bundled.
