#!/usr/bin/env python3
"""Markdown tables for the round-7 report (transport stage 4 + electronic screening)."""
import csv, json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / 'data'
V = list(csv.DictReader(open(D / 'verification.csv')))
Q = list(csv.DictReader(open(D / 'qTP2_full_filling.csv')))
P = list(csv.DictReader(open(D / 'path_gaps.csv')))
A = list(csv.DictReader(open(D / 'adp_stage4_core.csv')))
U = list(csv.DictReader(open(D / 'adp_ca_y_update.csv')))
CV = list(csv.DictReader(open(D / 'adp_core_vs_vacmax.csv')))
B = list(csv.DictReader(open(D / 'b_group.csv')))
F = json.loads((D / 'failure_records_stage4.json').read_text())


def f(v, p=4, d='n/a'):
    if v in (None, '', 'None'):
        return d
    try:
        return ('%.' + str(p) + 'f') % float(v)
    except Exception:
        return str(v)


def sci(v, p=2):
    try:
        return ('%.' + str(p) + 'e') % float(v)
    except Exception:
        return 'n/a'


def qtp_table():
    lines = ['| System | PBE 1_scf (eV) | PBE 2_bands (eV) | PBE dense (eV) | HSE gap (eV) | HSE direct (eV) | VBM k | CBM k | HSE E_F (eV) | scissor (eV) | HSE >= 0.2 eV | CGA |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in Q:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['system'], f(r['pbe_scf_gap'], 4), f(r['pbe_bands_gap'], 4), f(r['pbe_dense_gap'], 4),
            f(r['hse_gap'], 4), f(r['hse_direct'], 4), r['vbm_k'], r['cbm_k'], f(r['hse_ef'], 4),
            f(r['scissor'], 3), 'yes' if r['gap_ge_0p2'] == 'True' else '**no**', r['cga']))
    (D / 'qTP2_full_filling.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def path_table():
    lines = ['| System | path | k-points | PBE gap (eV) | direct (eV) | VBM k | CBM k | comparison |',
             '|---|---|---|---|---|---|---|---|']
    for r in P:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['system'], r['path'], r['nk'], f(r['pbe_gap'], 6), f(r['direct'], 6), r['vbm_k'], r['cbm_k'], r['compare']))
    (D / 'path_gaps.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def adp_table():
    lines = ['| System | axis | pts | C2D (N/m) | C2D R2 | E1(e) (eV) | R2(e) | E1(h) (eV) | R2(h) | mu_e(300 K) (cm2/Vs) | mu_h(300 K) (cm2/Vs) | tau_h(300 K) (ps) |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in A:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['system'], r['axis'], r['npts'], f(r['C2D_N_per_m'], 2), f(r['C2D_R2'], 4),
            f(r['E1_e'], 3), f(r['E1_e_R2'], 3), f(r['E1_h'], 3), f(r['E1_h_R2'], 3),
            sci(r['mu_e_300']), sci(r['mu_h_300']), sci(float(r['tau_h_300']) * 1e12 if r['tau_h_300'] else None)))
    (D / 'adp_stage4_core.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def ca_y_table():
    lines = ['| version | pts | C2D (N/m) | C2D R2 | E1(e) (eV) | R2(e) | E1(h) (eV) | R2(h) |',
             '|---|---|---|---|---|---|---|---|']
    for r in U:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['version'], r['npts'], f(r['C2D'], 2), f(r['C2D_R2'], 4), f(r['E1_e'], 3), f(r['E1_e_R2'], 3),
            f(r['E1_h'], 3), f(r['E1_h_R2'], 3)))
    (D / 'adp_ca_y_update.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def cv_table():
    lines = ['| System | reference | axis | pts | C2D (N/m) | E1(e) (eV) | R2(e) | E1(h) (eV) | R2(h) |',
             '|---|---|---|---|---|---|---|---|---|']
    for r in CV:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['system'], r['reference'], r['axis'], r['npts'], f(r['C2D'], 2), f(r['E1_e'], 2),
            f(r['E1_e_R2'], 2), f(r['E1_h'], 2), f(r['E1_h_R2'], 2)))
    (D / 'adp_core_vs_vacmax.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def b_table():
    lines = ['| System | job | ionic steps | Fmax (eV/A) | E0 (eV) | normal end | EDWAV | 2_scf | 3_dos | n_CC | Ba-Ba (A) |',
             '|---|---|---|---|---|---|---|---|---|---|---|']
    for r in B:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['system'], r['job'], r['n_ionic'], f(r['fmax_eV_A'], 6), f(r['E0'], 5),
            r['normal'], r['EDWAV'], r['scf_2_scf_ok'], r['dos_ok'], r['n_CC'], f(r['Ba_Ba_dist'], 3)))
    (D / 'b_group.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def fail_table():
    lines = ['| System | job | status | evidence |', '|---|---|---|---|']
    for r in F:
        lines.append('| %s | %s | %s | %s |' % (r['system'], r['job'], r['status'], r['evidence']))
    (D / 'failure_records_stage4.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def ver_table():
    lines = ['| Delivered directory | summary status | summary gap | our gap | match | normal | EDIFF | ionic | warnings |',
             '|---|---|---|---|---|---|---|---|---|']
    for r in V:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['delivered'].split('electronic_screening_inputs/')[-1].split('transport_stage4_inputs/')[-1],
            r['summary_status'], f(r['summary_gap'], 6), f(r['gap'], 6), r['gap_match'],
            r['normal'], r['scf'], r['ionic'], r['warnings']))
    (D / 'verification.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


if __name__ == '__main__':
    print(qtp_table()); print()
    print(path_table()); print()
    print(adp_table()); print()
    print(ca_y_table()); print()
    print(cv_table()); print()
    print(b_table()); print()
    print(fail_table())
    ver_table()
