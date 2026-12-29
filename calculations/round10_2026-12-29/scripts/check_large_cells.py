#!/usr/bin/env python3
"""Are the results of the cells with more than 200 atoms right?  Reads every OUTCAR and OSZICAR below calculations/ and writes to data/
  large_cells_task17_steps.csv   every ionic step of task 17: energy, largest force, sum of the forces on all atoms, number of electrons
  large_cells_same_twice.csv     the same cell calculated twice: difference of the energies in the first electronic steps
  large_cells_by_mpi.csv         every run of a large cell: exchange of data between the processes, sudden rises of the energy, wrong ionic steps;
                                 for comparison the runs of smaller cells with the same algorithm
  force_sum_all.csv              every calculation: largest sum of the forces (VASP prints it as "total drift"; it must be zero)
Run from anywhere: python3 calculations/round10_2026-12-29/scripts/check_large_cells.py      (a few seconds, standard library only)
"""
import csv, gzip, itertools, os, re
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.abspath(f'{HERE}/../..'); DATA = os.path.abspath(f'{HERE}/../data')
LIMIT = {58: .3}             # eV/A for ALGO = All; 0.1 for all other algorithms (inputs/stability_and_L1/forces.awk)


def text(folder, name):
    for p in (f'{folder}/{name}', f'{folder}/{name}.gz'):
        if os.path.exists(p): return gzip.open(p, 'rt', errors='replace') if p.endswith('gz') else open(p, errors='replace')


def outcar(folder):
    """one dictionary for a calculation, with one row for every finished ionic step"""
    R = dict(folder=folder, atoms=0, algo=0, hybrid=False, icharg=0, steps=[]); nelect = None; el = off = 0; conv = False; F = None; table = -1; s = {}
    try:
        for l in text(folder, 'OUTCAR'):
            if table >= 0:                                   # inside the table of forces
                if '-----' in l: table += 1; table = -1 if table == 2 else table
                else: F = max(F, sum(float(x) ** 2 for x in l.split()[3:6]) ** .5)
            elif 'NIONS =' in l and not R['atoms']: R['atoms'] = int(l.split()[-1])
            elif 'NELECT =' in l and nelect is None: nelect = float(l.split()[2])
            elif 'IALGO  =' in l: R['algo'] = int(l.split()[2])
            elif 'LHFCALC =' in l: R['hybrid'] = l.split()[2] == 'T'
            elif 'ICHARG =' in l: R['icharg'] = int(l.split()[2])
            elif l.startswith(' number of electron '): el += 1; off = float(l.split()[3]) - nelect
            elif 'aborting loop because EDIFF is reached' in l: conv = True
            elif 'TOTAL-FORCE (eV/Angst)' in l: table = 0; F = 0.
            elif 'total drift:' in l: s['sum'] = sum(float(x) ** 2 for x in l.split()[-3:]) ** .5
            elif 'free  energy   TOTEN' in l: s['F'] = float(l.split()[4])
            elif 'energy(sigma->0) =' in l: s['E0'] = float(l.split()[-1])
            elif 'LOOP+:' in l: R['steps'].append(dict(s, electronic=el, off=off, converged=conv, Fmax=F)); el = 0; conv = False; F = None; s = {}
    except (EOFError, OSError, ValueError): pass
    return R


def wrong(R, s): return s['converged'] and (s.get('sum', 0) > LIMIT.get(R['algo'], .1) or abs(s['off']) > 1e-3)


def energies(folder):
    """(algorithm, step, energy) of every electronic step; None between two ionic steps"""
    out = []; f = text(folder, 'OSZICAR')
    for l in f if f else []:
        m = re.match(r'(DAV|RMM|CGA|SDA|DMP): +(\d+) +(\S+)', l)
        if m:
            try: out.append((m[1], int(m[2]), float(m[3])))
            except ValueError: pass
        elif 'F=' in l: out.append(None)
    return out


def table(name, head, rows):
    with open(f'{DATA}/{name}', 'w', newline='') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(head); w.writerows(rows)
    print(f'{name}: {len(rows)} rows')


def main():
    D = sorted(d for d, _, F in os.walk(TOP) if 'OUTCAR' in F or 'OUTCAR.gz' in F); short = lambda d: d[len(TOP) + 1:]
    with Pool(4) as p: A = p.map(outcar, D, chunksize=2)
    table('force_sum_all.csv', ['calculation', 'atoms', 'IALGO', 'hybrid', 'ionic_steps', 'converged_steps', 'largest_force_sum_eV_A', 'largest_electron_error', 'wrong_steps'],
          [[short(R['folder']), R['atoms'], R['algo'], 'yes' if R['hybrid'] else 'no', len(R['steps']), sum(s['converged'] for s in R['steps']), '%.4f' % max([s.get('sum', 0) for s in R['steps'] if s['converged']] or [0]),
            '%.1e' % max([abs(s['off']) for s in R['steps'] if s['converged']] or [0]), sum(wrong(R, s) for s in R['steps']) if R['atoms'] > 200 else ''] for R in A])
    for name, S in (('up to 200 atoms', [R for R in A if R['atoms'] <= 200]), ('more than 200 atoms', [R for R in A if R['atoms'] > 200])):
        C = [(R, s) for R in S for s in R['steps'] if s['converged']]; big = sorted(s.get('sum', 0) for _, s in C)
        print(f'  {name}: {len(S)} calculations, {sum(len(R["steps"]) for R in S)} ionic steps, {len(C)} converged; force sum: median {big[len(big) // 2]:.4f}, 99 % {big[int(.99 * len(big))]:.3f}, largest', ['%.3f' % x for x in big[-6:]],
              '; largest electron error %.1e' % max(abs(s['off']) for _, s in C), '; judged wrong', sum(wrong(R, s) for R, s in C) if S and S[0]['atoms'] > 200 else '-')
    x = [s.get('sum', 0) for R in A if 100 < R['atoms'] <= 200 and not R['hybrid'] for s in R['steps'] if s['converged']]; print(f'  PBE, 120-122 atoms: {len(x)} converged steps, largest force sum {max(x):.4f}')

    # task 17
    rows = []; top = f'{TOP}/round10_2026-12-29/calculations/17_Ba_qHP_25pct/1_relax'
    for r in ('start', 'run_1', 'run_2', 'run_3', 'run_4', ''):
        R = next(a for a in A if a['folder'] == f'{top}/{r}'.rstrip('/'))
        for i, s in enumerate(R['steps'], 1):
            rows.append([r or 'run_5', i, s['electronic'], '%.5f' % s['F'], '%.4f' % s['Fmax'], '%.3f' % s['sum'], '%.4f' % s['off'], 'yes' if s['converged'] else 'no', 'not converged on purpose' if r == 'start' else 'wrong' if wrong(R, s) else 'right'])
    table('large_cells_task17_steps.csv', ['run', 'ionic_step', 'electronic_steps', 'free_energy_eV', 'largest_force_eV_A', 'sum_of_forces_eV_A', 'electron_error', 'converged', 'verdict'], rows)
    for r in rows: print('   ', *r)

    # the same cell twice: same first energy to 12 digits, same algorithm in the first steps
    B = [R for R in A if R['atoms'] >= 60]; key = {}
    for R in B:
        e = [x for x in energies(R['folder'])[:6] if x]; t = ''.join(itertools.islice(text(R['folder'], 'OUTCAR'), 3000)); m = [re.search(p, t) for p in (r'NBANDS= *(\d+)', r'NKPTS = +(\d+)', r'running +(\d+) mpi-ranks')]
        if len(e) > 3 and all(m): key.setdefault((R['atoms'], *(x[1] for x in m), e[0][2]), []).append((R, e))
    rows = []
    for k, v in sorted(key.items()):
        for (R, a), (S, b) in itertools.combinations(v, 2):
            d = [abs(x[2] - y[2]) for x, y in zip(a[:4], b[:4])]; same = {38: 'Normal', 58: 'All', 68: 'Fast', 53: 'Damped'}
            rows.append([k[0], short(R['folder']), short(S['folder']), same.get(R['algo'], R['algo']), same.get(S['algo'], S['algo'])] + ['%.6f' % x for x in d])
    table('large_cells_same_twice.csv', ['atoms', 'calculation_1', 'calculation_2', 'ALGO_1', 'ALGO_2'] + [f'energy_difference_step_{i}_eV' for i in (1, 2, 3, 4)], rows)
    for r in rows: print('   ', *r)

    # large cells by the way the processes exchange data
    rows = []; total = {}
    for R in A:
        f = text(R['folder'], 'vasp.log'); log = f.read() if f else ''; how = 'network library only (I_MPI_FABRICS=ofi, I_MPI_SHM=off)' if 'I_MPI_FABRICS=ofi' in log or 'I_MPI_SHM=off' in log else 'default (shared memory and network)'
        if R['atoms'] <= 200: how = 'for comparison: cells with 60 to 122 atoms'
        n = up = 0; old = None
        for x in energies(R['folder']):
            if x and x[0] in ('CGA', 'SDA') and x[1] > 12 and old: n += 1; up += x[2] - old[2] > .01      # after the 12th step the energy should only go down
            old = x
        if R['atoms'] <= 200 and not n: continue
        C = [s for s in R['steps'] if s['converged']]; w = sum(wrong(R, s) for s in C); rows.append([short(R['folder']), R['atoms'], how, n, up, len(C), w]); t = total.setdefault(how, [0] * 4)
        for i, x in enumerate((n, up, len(C), w)): t[i] += x
    table('large_cells_by_mpi.csv', ['calculation', 'atoms', 'exchange_of_data', 'conjugate_gradient_steps_after_the_12th', 'of_these_energy_rises_above_0.01_eV', 'converged_ionic_steps', 'of_these_wrong'], rows)
    for k, t in total.items(): print(f'    {k}: {t[1]} of {t[0]} electronic steps ({100 * t[1] / max(t[0], 1):.1f} %) with a rise, {t[3]} of {t[2]} ionic steps wrong')


if __name__ == '__main__': main()
