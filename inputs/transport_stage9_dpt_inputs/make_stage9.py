#!/usr/bin/env python3
"""Strain series still missing for level-1 transport: Sr@qHP (every cage filled) and Ca@qHP 50 %.  Run from anywhere:
    python3 inputs/transport_stage9_dpt_inputs/make_stage9.py
Five points (no strain, +-1 % along x and y), written by ../task_package/make_dpt.py.  INCARs of the series of Ba@qHP 50 %
(stage 6), which are those of Ca@qHP and Ba@qHP (round 6) apart from the parallel settings.
"""
import gzip, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../..'); CALC = ROOT + '/calculations/'
sys.dont_write_bytecode = True; sys.path.insert(0, ROOT + '/inputs/task_package'); import make_dpt        # noqa: E402
R5 = 'round5_2026-12-18/calculations/filling_50pct/Ca_qHP_50pct/'
SYS = {'Sr_qHP': ('Sr', 'round4_2026-12-14/calculations/transport_stage1/Sr_qHP/1_scf/POSCAR', 'round4_2026-12-14/calculations/transport_stage1/Sr_qHP/1_scf'),
       'Ca_qHP_50pct': ('Ca', R5 + '1_relax/CONTCAR', R5 + '2_scf')}
old = lambda step: open(f'{ROOT}/inputs/transport_stage6_dpt_inputs/Ba_qHP_50pct/eps_0/{step}/INCAR').read()
for name, (metal, structure, scf) in SYS.items():
    shutil.rmtree(f'{HERE}/{name}', ignore_errors=True)
    e0 = float(re.findall(r'energy\(sigma->0\) = +(-?\d+\.\d+)', gzip.open(f'{CALC}{scf}/OUTCAR.gz', 'rt', errors='replace').read())[-1])
    make_dpt.series(f'{HERE}/{name}', name, open(CALC + structure).read(), old('1_relax'), old('2_static'), (4, 3), (8, 6), e0, f'C\n{metal}_sv\n')
    print(name, 'written, E0 = %.2f eV' % e0)
