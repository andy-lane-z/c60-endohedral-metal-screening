#!/usr/bin/env python3
"""Render the Markdown tables for the round-5 report (filling series + transport stage 2)."""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / 'data'
FILL = list(csv.DictReader(open(D / 'filling_series.csv')))
HSE = list(csv.DictReader(open(D / 'hse_gaps.csv')))
ADP = list(csv.DictReader(open(D / 'adp_summary.csv')))
FAIL = json.loads((D / 'failure_records.json').read_text())
TJ = list(csv.DictReader(open(D / 'transport_stage2_jobs.csv')))
FJ = list(csv.DictReader(open(D / 'filling_jobs.csv')))


def f(v, p=4, d='n/a'):
    if v in (None, '', 'None'):
        return d
    try:
        return ('%.' + str(p) + 'f') % float(v)
    except Exception:
        return str(v)


def filling_table():
    lines = ['| System | status | PBE gap (eV) | direct (eV) | VBM (eV) | CBM (eV) | midgap (eV) | nk | relax steps | Fmax (eV/A) | cell a/b (A) | metal disp (A) | M-C min (A) |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in FILL:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s/%s | %s | %s |' % (
            r['system'], r['status'], f(r.get('dense_gap'), 4), f(r.get('dense_direct'), 4),
            f(r.get('dense_vbm'), 4), f(r.get('dense_cbm'), 4), f(r.get('midgap'), 4),
            f(r.get('dense_nk'), 0), f(r.get('relax_n_ionic'), 0), f(r.get('relax_fmax'), 4),
            f(r.get('cell_a'), 3), f(r.get('cell_b'), 3), f(r.get('metal_disp'), 3), f(r.get('mc_min'), 3)))
    (D / 'filling_series.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def hse_table():
    lines = ['| System | status | PBE gap (eV) | HSE gap (eV) | HSE direct (eV) | HSE VBM (eV) | HSE CBM (eV) | HSE E_F (eV) | nk |',
             '|---|---|---|---|---|---|---|---|---|']
    for r in HSE:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['system'], r['status'], f(r.get('pbe_gap'), 4), f(r.get('hse_gap'), 4),
            f(r.get('hse_direct'), 4), f(r.get('hse_vbm'), 4), f(r.get('hse_cbm'), 4),
            f(r.get('hse_ef'), 4), f(r.get('hse_nk'), 0)))
    (D / 'hse_gaps.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def adp_table():
    lines = ['| System | C2D x (N/m) | C2D y (N/m) | E1(e) x/y (eV) | E1(h) x/y (eV) | m*_e x/y (m_e) | m*_h x/y (m_e) | mu_e(300 K) x/y (cm2/Vs) | mu_h(300 K) x/y (cm2/Vs) | tau_h(300 K) x/y (ps) |',
             '|---|---|---|---|---|---|---|---|---|---|']
    for r in ADP:
        lines.append('| %s | %s | %s | %s / %s | %s / %s | %s / %s | %s / %s | %s / %s | %s / %s | %s / %s |' % (
            r['system'], f(r.get('x_C2D_N_per_m'), 1), f(r.get('y_C2D_N_per_m'), 1),
            f(r.get('x_E1_e'), 2), f(r.get('y_E1_e'), 2), f(r.get('x_E1_h'), 2), f(r.get('y_E1_h'), 2),
            f(r.get('electron_m_x'), 2), f(r.get('electron_m_y'), 2),
            f(r.get('hole_m_x'), 2), f(r.get('hole_m_y'), 2),
            ('%.2e' % float(r['x_mu_e_300'])) if r.get('x_mu_e_300') else 'n/a',
            ('%.2e' % float(r['y_mu_e_300'])) if r.get('y_mu_e_300') else 'n/a',
            ('%.2e' % float(r['x_mu_h_300'])) if r.get('x_mu_h_300') else 'n/a',
            ('%.2e' % float(r['y_mu_h_300'])) if r.get('y_mu_h_300') else 'n/a',
            ('%.2e' % (float(r['x_tau_h_300']) * 1e12)) if r.get('x_tau_h_300') else 'n/a',
            ('%.2e' % (float(r['y_tau_h_300']) * 1e12)) if r.get('y_tau_h_300') else 'n/a'))
    (D / 'adp_summary.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def failure_table():
    lines = ['| System | stage | status | evidence |', '|---|---|---|---|']
    for r in FAIL:
        lines.append('| %s | %s | %s | %s |' % (r['system'], r['stage'], r['status'], r['evidence']))
    (D / 'failure_records.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def jobs_summary():
    from collections import Counter
    c = Counter((r['archive'], r['state']) for r in TJ + FJ)
    lines = ['| archive | state | count |', '|---|---|---|']
    for (a, s), n in sorted(c.items()):
        lines.append('| %s | %s | %d |' % (a, s, n))
    (D / 'jobs_summary.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


if __name__ == '__main__':
    print(filling_table()); print()
    print(hse_table()); print()
    print(adp_table()); print()
    print(failure_table()); print()
    print(jobs_summary())
