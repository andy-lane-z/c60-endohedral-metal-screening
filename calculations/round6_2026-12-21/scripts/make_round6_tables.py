#!/usr/bin/env python3
"""Markdown tables for the round-6 report (filling stage 3 verification)."""
import csv, json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / 'data'
G = list(csv.DictReader(open(D / 'gap_comparison.csv')))
H = list(csv.DictReader(open(D / 'hse_stage3.csv')))
F = list(csv.DictReader(open(D / 'adp_fits_stage3.csv')))
J = list(csv.DictReader(open(D / 'stage3_jobs.csv')))
P = list(csv.DictReader(open(D / 'adp_points_stage3.csv')))
FAIL = json.loads((D / 'failure_records_stage3.json').read_text())


def f(v, p=4, d='n/a'):
    if v in (None, '', 'None'):
        return d
    try:
        return ('%.' + str(p) + 'f') % float(v)
    except Exception:
        return str(v)


def gap_table():
    lines = ['| System | filling | method | gap (eV) | direct (eV) | VBM (eV) | CBM (eV) | k-points | E_F (eV) | status |',
             '|---|---|---|---|---|---|---|---|---|---|']
    for r in G:
        lines.append('| %s | %s%% | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['system'], r['filling_pct'], r['method'], f(r['gap'], 4), f(r['direct'], 4),
            f(r['vbm'], 4), f(r['cbm'], 4), r['nk'] or 'n/a', f(r['ef'], 4), r['status']))
    (D / 'gap_comparison.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def hse_table():
    lines = ['| System | HSE gap (eV) | direct (eV) | VBM (eV) | CBM (eV) | VBM k | CBM k | E_F (eV) | E0 (eV) | k-points | CGA | normal | SCF marker | warnings |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in H:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['system'], f(r['gap'], 6), f(r['direct'], 6), f(r['vbm'], 4), f(r['cbm'], 4),
            r['vbm_k'], r['cbm_k'], f(r['ef'], 4), f(r['e0'], 4), r['nk'], r['cga'],
            r['normal'], r['scf_marker'], r['warnings']))
    (D / 'hse_stage3.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def adp_table():
    lines = ['| System | axis | C2D (N/m) | energy R2 | hole E1 (eV) | hole R2 | electron E1 (eV) | electron R2 | points | status |',
             '|---|---|---|---|---|---|---|---|---|---|']
    for r in F:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['system'], r['axis'], f(r['C2D_N_per_m'], 2), f(r['energy_R2'], 4 - 1 if False else 4),
            f(r['hole_E1_eV'], 3), f(r['hole_R2'], 3), f(r['electron_E1_eV'], 3), f(r['electron_R2'], 3),
            r['npoints'], r['status']))
    (D / 'adp_fits_stage3.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def points_table():
    lines = ['| System | strain | energy (eV) | area (A2) | VBM-vac (eV) | CBM-vac (eV) | vacuum (eV) | boundary range (eV) |',
             '|---|---|---|---|---|---|---|---|']
    for r in P:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['system'], r['strain_tag'], f(r['energy_sigma0_eV'], 6), f(r['area_A2'], 2),
            f(r['VBM_vac_eV'], 4), f(r['CBM_vac_eV'], 4), f(r['vacuum_max_eV'], 4), f(r['boundary_range_eV'], 4)))
    (D / 'adp_points_stage3.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def jobs_table():
    c = Counter(r['state'] for r in J)
    lines = ['| state | count |', '|---|---|']
    for s, n in c.items():
        lines.append('| %s | %d |' % (s, n))
    (D / 'stage3_jobs_summary.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def fail_table():
    lines = ['| System | job | status | evidence |', '|---|---|---|---|']
    for r in FAIL:
        lines.append('| %s | %s | %s | %s |' % (r['system'], r['job'], r['status'], r['evidence']))
    (D / 'failure_records_stage3.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


if __name__ == '__main__':
    print(gap_table()); print()
    print(hse_table()); print()
    print(adp_table()); print()
    print(jobs_table()); print()
    print(fail_table())
