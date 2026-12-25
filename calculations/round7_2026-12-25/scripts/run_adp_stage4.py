#!/usr/bin/env python3
"""Recompute the full-fill Ca/Ba ADP with the new Ca y+1% static point (stage 4, 2026-12-25).

The updated adp_analysis.py delivered with stage 4 uses the mean electrostatic potential at
the C cores as the energy reference (recommended for these polar, off-centre-metal sheets).
The 17 static points of round 6 are taken from ../round6_2026-12-21/calculations/adp_strain;
the new Ca y_p1.0pct static point from calculations/stage4/ca_y_p1.0pct_static. The script
builds a temporary merged tree and runs the delivered script twice (Ca and Ba).

Writes data/adp_Ca_qHP.json, data/adp_Ba_qHP.json and their .log files.
"""
import argparse, shutil, subprocess, sys
from pathlib import Path

ROUND = Path(__file__).resolve().parent.parent
REPO = ROUND.parent
R6 = REPO / 'round6_2026-12-21' / 'calculations' / 'adp_strain'
NEW = ROUND / 'calculations' / 'stage4' / 'Ca_qHP_adp_strain_y_p1.0pct_static'
SCRIPT = ROUND / 'calculations' / 'stage4' / 'scripts' / 'adp_analysis.py'
DENSE_ROOT = Path('/mnt/e/backup/joint_research_project/zxy/C60_1207_results_20261214_135406/transport_stage1_inputs')

STRAINS = ['eps_0', 'x_m1.0pct', 'x_m0.5pct', 'x_p0.5pct', 'x_p1.0pct',
           'y_m1.0pct', 'y_m0.5pct', 'y_p0.5pct', 'y_p1.0pct']
FILES = ['OUTCAR', 'OUTCAR.gz', 'EIGENVAL', 'EIGENVAL.gz', 'POSCAR', 'CONTCAR',
         'LOCPOT_planar_average.csv', 'INCAR', 'KPOINTS', 'OSZICAR', 'vasp.log']


def build(tmp):
    for sysname in ['Ca_qHP', 'Ba_qHP']:
        for strain in STRAINS:
            dst = tmp / sysname / strain / '2_static'
            dst.mkdir(parents=True, exist_ok=True)
            src = NEW if (sysname == 'Ca_qHP' and strain == 'y_p1.0pct') else R6 / sysname / strain / '2_static'
            for f in FILES:
                p = src / f
                if p.exists():
                    shutil.copy2(p, dst / f)


def run(tmp, sysname):
    dense = DENSE_ROOT / sysname / '3_dense_dos_boltztrap'
    if not dense.exists():
        raise SystemExit('dense stage-1 directory not found: %s (needed for the effective masses)' % dense)
    out = subprocess.run([sys.executable, str(SCRIPT), str(tmp / sysname), str(dense), '--ref', 'core'],
                         capture_output=True, text=True, cwd=str(tmp))
    log = out.stdout + out.stderr
    (ROUND / 'data' / ('adp_%s.log' % sysname)).write_text(log)
    shutil.copy2(tmp / ('adp_%s.json' % sysname), ROUND / 'data' / ('adp_%s.json' % sysname))
    print(log)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tmp', default='/tmp/adp_stage4_merged')
    a = ap.parse_args()
    tmp = Path(a.tmp)
    if tmp.exists():
        shutil.rmtree(tmp)
    build(tmp)
    for sysname in ['Ca_qHP', 'Ba_qHP']:
        run(tmp, sysname)


if __name__ == '__main__':
    main()
