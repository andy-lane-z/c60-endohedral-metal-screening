#!/usr/bin/env python3
"""Markdown tables for the round-8 report (stage-5 DPT and qTP2 Hessians)."""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / 'data'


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


def ver_table():
    rows = list(csv.DictReader(open(D / 'verification.csv')))
    lines = ['| Check | Result | Total / note |', '|---|---|---|']
    for r in rows:
        lines.append('| %s | %s | %s |' % (r['check'], r['value'], r['total']))
    (D / 'verification.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def strain_table():
    rows = list(csv.DictReader(open(D / 'dpt_strains.csv')))
    lines = ['| System | strain | E_rel (meV) | VBM (eV) | CBM (eV) | gap (eV) | direct (eV) | E_F (eV) | VBM k | CBM k | vac up/lo (eV) | relax: steps / Fmax (eV/A) | static |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s / %s | %s / %s | %s/%s |' % (
            r['metal'], r['strain_tag'], f(r['E_rel_meV'], 2), f(r['vbm'], 4), f(r['cbm'], 4), f(r['gap'], 4),
            f(r['direct'], 4), f(r['EF'], 4), r['vbm_k'], r['cbm_k'], f(r['vac_up'], 3), f(r['vac_lo'], 3),
            r['relax_steps'], f(r['relax_fmax'], 4), r['static_normal'], r['static_scf']))
    (D / 'dpt_strains.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def fits_table():
    rows = list(csv.DictReader(open(D / 'dpt_stage5_fits.csv')))
    lines = ['| System | dir | carrier | C2D (N/m) | C2D R2 | E1 vacmean (eV) | R2 | E1 core | E1 upper | E1 lower | m_x / m_y (m_e) | tau_Takagi (s) |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s / %s | %s |' % (
            r['system'], r['direction'], r['carrier'], f(r['C2D_N_per_m'], 1), f(r['C2D_R2'], 3),
            f(r['E1_vacmean_eV'], 3), f(r['R2_vacmean'], 3), f(r['E1_core_eV'], 3), f(r['E1_upper_eV'], 3),
            f(r['E1_lower_eV'], 3), f(r['m_x'], 2), f(r['m_y'], 2), sci(r['tau_Takagi_300K_s'])))
    (D / 'dpt_fits.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def pf_table():
    rows = list(csv.DictReader(open(D / 'dpt_stage5_pf.csv')))
    lines = ['| System | treatment | T (K) | carrier | dir | E1 (eV) | R2 | tau_Takagi (s) | tau_eff at PFmax (s) | PF (uW/cm/K2) | S (uV/K) | n2D (cm-2) | ke (W/m/K) | ZT (kL=5) |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        lines.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['system'], r['hse_treatment'], r['T_K'], r['carrier'], r['direction'], f(r['E1_eV'], 3),
            f(r['E1_R2'], 3), sci(r['tau_Takagi_s']), sci(r['tau_eff_at_PFmax_s']), f(r['PF_uW_cmK2'], 1),
            f(r['S_uVK'], 1), sci(r['n2D_cm2'], 2), f(r['kappa_e_W_mK'], 2), f(r['ZT_kappaL_5'], 2)))
    (D / 'dpt_stage5_pf.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def hessian_table():
    rows = list(csv.DictReader(open(D / 'hessian_qTP2.csv')))
    lines = ['| System | mode | frequency (THz) | character | in-plane fraction | metal (dx, dy, dz) |',
             '|---|---|---|---|---|---|']
    for r in rows:
        lines.append('| %s | %s | %s | %s | %s | (%s, %s, %s) |' % (
            r['metal'], r['mode'], f(r['freq_THz'], 3), r['character'], f(r['in_plane_frac'], 2),
            f(r['dx'], 2), f(r['dy'], 2), f(r['dz'], 2)))
    (D / 'hessian_qTP2.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def hessian_comp_table():
    rows = list(csv.DictReader(open(D / 'hessian_comparison.csv')))
    lines = ['| Metal | qHP modes (THz) | qTP2 modes (THz) | qHP min | qTP2 min | shift of min | qTP2 lowest character |',
             '|---|---|---|---|---|---|---|']
    for r in rows:
        lines.append('| %s | %s | %s | %s | %s | %s | %s |' % (
            r['metal'], r['qHP_modes_THz'], r['qTP2_modes_THz'], f(r['qHP_min_THz'], 3),
            f(r['qTP2_min_THz'], 3), f(r['delta_min_THz'], 3), r['qTP2_lowest_character']))
    (D / 'hessian_comparison.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


if __name__ == '__main__':
    print(ver_table()); print()
    print(strain_table()); print()
    print(fits_table()); print()
    print(pf_table()); print()
    print(hessian_table()); print()
    print(hessian_comp_table())
