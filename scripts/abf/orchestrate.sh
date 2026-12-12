#!/bin/bash
set -e
cd ~/arkhe-auth
if [ "$ARKHE_ABF_MODE" = "offline" ]; then
  echo ">> ABF OFFLINE - malla fija"
  python scripts/abf/run_abf.py --mode offline --mesh data/meshes/mesh_2026-12-11.json --N 1000
else
  echo ">> ABF ONLINE - adaptativo Ec.(34)"
  python scripts/abf/run_abf.py --mode online --zeta 0.4 --N 1000
fi
cat data/abf_last.json | python -c "import json,sys; d=json.load(sys.stdin); print(f\"PROD pasos={d['n_steps']} CESS={d['cess_mean']:.3f} ESS={d['ess']:.3f}\")"
