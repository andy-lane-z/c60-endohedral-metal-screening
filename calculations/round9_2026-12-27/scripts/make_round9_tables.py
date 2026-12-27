#!/usr/bin/env python3
"""Markdown tables for the round-9 report (failed 06/07/17 and cage weights)."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / 'data'


def f(v, p=1, d='n/a'):
    if v in (None, '', 'None'):
        return d
    try:
        return ('%.' + str(p) + 'f') % float(v)
    except Exception:
        return str(v)


def failed_table():
    rows = list(csv.DictReader(open(D / 'failed_jobs.csv')))
    lines = ['| System | task | run | job | atoms / e- | ALGO / TIME / NELM / SIGMA | k mesh | NCORE / KPAR | LWAVE / LCHARG | last DAV | E at last DAV (eV) | EDWAV (last logged; values over ranks) |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        lines.append('| %s | %s | %s | %s | %s / %s | %s / %s / %s / %s | %s | %s / %s | %s / %s | %s | %s | %s |' % (
            r['system'], r['task'], r['run'], r['jobid'], r['atoms'], r['nelect'], r['algo'], r['time'], r['nelm'],
            r['sigma'], r['kmesh'], r['ncore'], r['kpar'], r['lwave'], r['lcharg'], r['last_dav'],
            f(r['last_energy_eV'], 2), r['edwav'] + ' [' + r['edwav_values'] + ']'))
    (D / 'failed_jobs.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def steps_table():
    rows = list(csv.DictReader(open(D / 'failed_scf_steps.csv')))
    lines = ['| System | run | DAV step | E (eV) | dE (eV) | rms |', '|---|---|---|---|---|---|']
    for r in rows:
        lines.append('| %s | %s | %s | %s | %s | %s |' % (r['system'], r['run'], r['step'], f(r['energy_eV'], 3),
                                                         f(r['dE_eV'], 3), f(r['rms'], 3)))
    (D / 'failed_scf_steps.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def bands_table():
    rows = list(csv.DictReader(open(D / 'cage_weights_bands.csv')))
    lines = ['| System | band | role | E range (eV) | width (meV) | metal-containing cage | cage 1 | empty cage / cage 2 | metal atom |',
             '|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        second = 'empty cage' if r['empty_cage_pct'] != '' else 'cage 2'
        val = r['empty_cage_pct'] if r['empty_cage_pct'] != '' else r['cage2_pct']
        lines.append('| %s | %s | %s | %s – %s | %s | %s%% | %s%% | %s %s%% | %s%% |' % (
            r['label'], r['band'], r['role'], f(r['energy_min_eV'], 3), f(r['energy_max_eV'], 3), f(r['width_meV'], 1),
            f(r['metal_cage_pct'], 1), f(r['cage1_pct'], 1), second, f(val, 1), f(r['metal_atom_pct'], 1)))
    (D / 'cage_weights_bands.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def allbands_table():
    rows = list(csv.DictReader(open(D / 'cage_weights_all_bands.csv')))
    lines = ['| System | band | offset | role | width (meV) | cage 1 | empty / cage 2 | metal atom |', '|---|---|---|---|---|---|---|---|']
    for r in rows:
        second = r['empty_cage_pct'] if r['empty_cage_pct'] != '' else r['cage2_pct']
        lines.append('| %s | %s | %+d | %s | %s | %s%% | %s%% | %s%% |' % (
            r['label'], r['band'], int(r['band_offset']), r['role'], f(r['width_meV'], 1),
            f(r['cage1_pct'], 1), f(second, 1), f(r['metal_atom_pct'], 1)))
    (D / 'cage_weights_all_bands.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def status_table():
    rows = list(csv.DictReader(open(D / 'task_status_2026-12-27.csv')))
    lines = ['> The recommendations are out of date: 11-14 fail like 17 with the old inputs. See `../report/cause_and_fix_2026-12-27.md`.', '',
             '| task | system | status on 2026-12-27 | recommendation |', '|---|---|---|---|']
    for r in rows:
        lines.append('| %s | %s | %s | %s |' % (r['task'], r['system'], r['status_2026-12-27'], r['recommendation']))
    (D / 'task_status_2026-12-27.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


def ver_table():
    rows = list(csv.DictReader(open(D / 'verification.csv')))
    lines = ['| Check | Recomputed | Delivered / expected | Match |', '|---|---|---|---|']
    for r in rows:
        lines.append('| %s | %s | %s | %s |' % (r['check'], r['value'], r['expected'], r['match']))
    (D / 'verification.md').write_text('\n'.join(lines) + '\n')
    return '\n'.join(lines)


if __name__ == '__main__':
    print(failed_table()); print()
    print(steps_table()); print()
    print(bands_table()); print()
    print(allbands_table()); print()
    print(status_table()); print()
    print(ver_table())
