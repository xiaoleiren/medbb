#!/usr/bin/env bash
set -euo pipefail
python src/generate_tables.py
python src/generate_figures.py
python src/consistency_checks.py
