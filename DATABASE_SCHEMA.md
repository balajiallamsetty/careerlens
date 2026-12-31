# MongoDB Atlas

The first request upserts profiles with the unique built-in _id index on local. One document stores integer revision, unique arrays skills, done, subjects, interests, and strings target, mode, education, certifications, projects and experience. The server validates types, membership and prerequisite integrity before writing. No additional index is needed for exact primary-key reads. Replacement matches both _id and revision. A conflict returns 409. Reset replaces the record with empty values and increments revision. No other records are deleted. There is no SQL store. CSVs contain static, versioned curriculum data only.

To verify live connectivity use a fresh installation, enter a fictional profile, reload, restart and confirm the saved target. Complete and undo one task, then reset the fictional profile. Do not reset existing personal data for testing.
