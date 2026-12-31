# Loopback API

Use same-origin HTTP on the configured port. One trusted OS user. No public authentication. Responses are JSON except PDF and static resources. Errors use an error string. Input errors return 422, stale revisions 409, oversized bodies 413, unsupported content type 415, disallowed origin 403 and unavailable Atlas 503.

| Method and route | Input | Output |
|---|---|---|
| GET /api/state | None | profile, catalog, ranks, storage |
| POST /api/import | multipart file field file | text, education, projects, experience, certifications and suggestions |
| POST /api/suggest | {"text":"Python, ReactJS"} | exact, suggestions, mode, truncated |
| POST /api/save | Complete profile from state with edited fields and original revision | Updated state |
| POST /api/reset | {"revision":1} with current revision | Cleared state |
| GET /api/report?revision=1 | Current revision | PDF attachment |

Use application/json for other POSTs. To complete a step append one eligible skill to done and save. Remove one to undo. Use the server-returned revision for the next request.
