# Verification record

Python 3.12, Linux x64. Clean virtual environment installation and pip check succeeded. Twelve unittest cases passed across catalogue, evidence and API suites. Tests include 1,000 randomized role-plan checks, format rejection, section extraction, profile validation, conflict, cross-origin rejection, blocked steps, undo, reset and PDF inspection. The test client emits a Starlette deprecation warning for httpx. Application runtime is unaffected.

Chromium exercised manual entry, suggestion review, ranking, target selection, gap analysis, completion, undo, PDF download and reset in temporary memory. All six screens checked for horizontal overflow at 360, 768, 1024, 1280, 1440 and 1920 px. See screens.png for selected views. To repeat, install playwright and pillow separately, run python -m playwright install chromium, launch a fresh temporary server on 8501 and execute python browser_check.py. It resets only a fresh temporary profile.

On the initial Linux test runtime, 30 warm in-process API samples produced p95 0.1152 seconds for a synthetic two-page PDF import and 0.0156 seconds for saves. First import was 1.8898 seconds. These timings exclude browser rendering and Atlas.

No claim that all 45 planned specification checks were individually executed. Live Atlas persistence, Windows setup, volunteer tasks, full keyboard and zoom audit, external course availability and independent academic evaluation remain unverified.
