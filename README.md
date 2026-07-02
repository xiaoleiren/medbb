# Anonymous Replication Artifact

This repository contains the anonymous replication artifact for a WINE submission on metamorphic elicitation in AI-saturated DeFi audit markets.

The artifact is intentionally scoped as a **replication package**, not as a production audit platform. It regenerates the calibrated welfare tables, coalition-deterrence tables, sensitivity checks, and figures reported in the manuscript from fixed parameter files and deterministic scripts.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
bash reproduce_all.sh
```

Expected runtime: under one minute on a typical laptop. No API keys, external services, private data, or network access are required.

## What is reproduced

The scripts generate:

- `updated_synthetic.csv` / `.tex`: one-period analytical welfare margins over the variant grid.
- `q_sensitivity.csv` / `.tex`: freed-capacity sensitivity and lower-bound gap stress.
- `corr_sensitivity.csv` / `.tex`: effective-sample-size correction for positive cross-variant correlation.
- `shock_calib.csv` / `.tex`: alternative AI-slop shock calibrations.
- `coalition_grid.csv` / `.tex`: coalition-deterrence margin over the variant grid.
- `coalition_size_grid.csv` / `.tex`: coalition-size sensitivity used to interpret the coalition-size figure.
- `shock_margin.csv` / `.tex`: analytical welfare-region check at the dynamic-shock population size.
- `tail_risk.csv` / `.tex`: tail-risk recalibration of the severity normalization.
- PDF figures corresponding to the manuscript's sensitivity panels.

A consistency check verifies the numbers used in the main tables, including the previously error-prone `q_sensitivity` and `shock_calib` rows.

## Directory layout

```text
configs/        Fixed model and calibration parameters
src/            Deterministic table and figure generation scripts
outputs/        Generated CSV, TeX, and figure outputs
reproduce_all.sh  Full regeneration and consistency-check entry point
run_checks.sh     Consistency-check entry point
```

## Anonymous-review note

This repository contains no author names, affiliations, emails, personal paths, commit history, private data, or API credentials. During double-blind review, please use an anonymous mirror or upload this exact archive through an approved anonymous artifact mechanism.

## Scope limitations

The artifact reproduces numerical stress tests and analytical margins. It does not implement a production smart-contract variant generator, validator workflow, or bug bounty platform. Variant generation is treated as the technological primitive described in the manuscript.
