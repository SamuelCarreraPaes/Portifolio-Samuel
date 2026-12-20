#!/usr/bin/env bash
# Reproduz todas as simulacoes, validacoes e figuras (~45-60 min em 4 nucleos).
set -euo pipefail
cd "$(dirname "$0")"
pip install -q -r requirements.txt
python3 01_lense_thirring/lt_orbits.py          | tee results/lt_log.txt
python3 02_hydro/test_hydro.py                  | tee results/hydro_log.txt
python3 03_bar_inflow/bar_inflow.py             | tee results/bar_log.txt
python3 03_bar_inflow/budget_convergence.py     | tee results/bar_budget_log.txt
python3 04_feedback_geometry/feedback_geometry.py | tee results/feedback_log.txt
python3 05_inference/h1_alignment.py            | tee results/h1_log.txt
python3 05_inference/h2_kinematics.py           | tee results/h2_log.txt
python3 06_self_regulation/self_regulation.py   | tee results/self_regulation_log.txt
python3 06_self_regulation/robustness.py        | tee results/self_regulation_robustness_log.txt
# Extensões da continuação; H1 observacional é reproduzido separadamente.
python3 06_self_regulation/geometry_coupling.py | tee results/geometry_coupling_log.txt
python3 06_self_regulation/stellar_mass_diagnostic.py | tee results/stellar_mass_diagnostic_log.txt
# C2/C3 — circulação e separação temporal (C3 verifica o caso base contra C2).
python3 06_self_regulation/multi_reservoir.py | tee results/multi_reservoir_log.txt
python3 06_self_regulation/preassembly_test.py | tee results/preassembly_test_log.txt
