#!/bin/sh
set -eu
cd "$(dirname "$0")"
test -f .env || cp .env.example .env
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python prepare_model.py
