# CareerLens

A private, single-learner career workspace for text PDFs, DOCX files and manual profiles. Python 3.12 x64 is recommended. The browser client uses native JavaScript and CSS, so no Node installation is needed.

## Windows setup
Extract the ZIP, open PowerShell inside CareerLens and run

    .\setup.ps1

Setup creates .venv and copies .env.example only when .env is absent. It installs the packages and downloads approximately 91 MB of checksum-verified MiniLM files. Use an internet connection. Edit .env locally. Supply MONGODB_URI from Atlas using a database user authorized for career_lens and allow your computer's IP in Atlas. Encode special characters in the password. Leave PORT and MONGODB_DB_NAME at their defaults unless required.

    .\start.ps1

Open http://127.0.0.1:8501 and check that the header reads MongoDB Atlas. Stop with Ctrl+C. Restart after changing .env. If scripts are disabled, use the equivalent commands in PowerShell.

    py -3.12 -m venv .venv
    Copy-Item -Path .env.example -Destination .env -Confirm
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe prepare_model.py
    .\.venv\Scripts\python.exe server.py

Skip the copy if .env exists. Add the Atlas URI before starting the server.

## Linux or macOS

Run sh setup.sh, edit .env, then sh start.sh. Use a platform with Python 3.12 and compatible ONNX Runtime wheels. Tested on Linux x64. Windows and macOS remain unverified.

## Walkthrough

Use fictional information for a shared demonstration. Import a selectable-text document up to 5 MiB and ten PDF pages, or enter skills manually. Try Python, SQL and Git. Click Find skills if using free text. Check the skills yourself. Related suggestions receive no automatic credit. Review all background fields before saving. Add interests or subjects, compare the top five, select any of ten targets, inspect weighted gaps, then complete an available exercise. Undo through the completion list. Download the assessment in Report. Reset under Profile removes the saved fields and progress. Copies you download remain on disk.

One database holds one shared profile for this installation. Anyone with local access can view or change it. Do not host publicly. Uploaded documents are parsed locally. Saving sends reviewed fields and progress to Atlas. A blank URI selects temporary memory only, lost on server restart. Configured connection failures stop access instead of silently switching storage.

## Troubleshooting and tests

For locked PDFs or scans, provide text or enter details manually. Shorten sections to 500 characters. For missing semantic weights rerun prepare_model.py with the virtual environment interpreter. For stale revisions reload before editing. For Atlas errors check the URI, credentials, IP access and DNS. To change the port edit PORT and open the corresponding address.

Use the virtual environment Python to run python -m unittest -v, python benchmark.py and python evaluate.py. The latter two require the downloaded model. See TEST_VALIDATION_REPORT.md for optional browser tools.
"# CareerLens" 
