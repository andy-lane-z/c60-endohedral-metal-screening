#!/usr/bin/env python3
"""Zips of the calculations still to be run, one numbered folder per job.
    python3 inputs/task_package/make_package.py OUTPUT_FOLDER
Package 1 (tasks 01-08): transport_stage5_inputs and transport_stage6_dpt_inputs; package 2 (09-18): partly filled
networks, transport_stage7_filling_inputs.  Inputs are copied unchanged.  Package 3: everything left after round 8
(06-18); 06 and 07 skip the SCF that diverged (run_retry_1b.slurm becomes run.slurm, 1_scf is left out).  Package 4 (19-22):
Sr@qHP 50 % and the spin states of Na@qHP, transport_stage8_check_inputs.  Package 5 (23-35): deformation potentials; 23 and 24 from
transport_stage9_dpt_inputs, 25-35 are written on the cluster by make_dpt.py from the finished tasks 09-19.
    python3 inputs/task_package/make_package.py OUTPUT_FOLDER C60_next_tasks_2026-12-26      (this package only)
"""
import os, shutil, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); INP = os.path.dirname(HERE); S9 = 'transport_stage9_dpt_inputs'; S5, S6, S7, S8 = 'transport_stage5_inputs', 'transport_stage6_dpt_inputs', 'transport_stage7_filling_inputs', 'transport_stage8_check_inputs'
TASKS = [('01_DPT_Sr_qTP2', S6, 'Sr_qTP2'), ('02_DPT_Ca_qTP2', S6, 'Ca_qTP2'), ('03_hessian_Sr_qTP2', S5, '2_hessian_Sr_qTP2'),
         ('04_hessian_Ca_qTP2', S5, '2_hessian_Ca_qTP2'), ('05_hessian_Ba_qTP2', S5, '2_hessian_Ba_qTP2'),
         ('06_SCF_DOS_Ba50_zigzag', S5, '1_Ba50_zigzag_2x1'), ('07_SCF_DOS_Ba50_double_rows', S5, '1_Ba50_double_rows_1x2'),
         ('08_DPT_Ba50_qHP', S6, 'Ba_qHP_50pct')]
FILL = ['Sr_qTP2_50pct', 'Ca_qTP2_50pct', 'Sr_qTP2_25pct', 'Sr_qTP2_75pct', 'Ca_qTP2_25pct', 'Ca_qTP2_75pct',
        'Ca_qHP_25pct', 'Ca_qHP_75pct', 'Ba_qHP_25pct', 'Ba_qHP_75pct']
PACKAGES = [('C60_tasks_2026-12-25', TASKS, 'README.md'),
            ('C60_filling_tasks_2026-12-25', [(f'{9 + i:02d}_fill_{s}', S7, s) for i, s in enumerate(FILL)], 'README_filling.md')]
PACKAGES.append(('C60_next_tasks_2026-12-26', TASKS[5:] + PACKAGES[1][1], 'README_next.md'))
PACKAGES.append(('C60_tasks_19-22_Sr50_Na_spin', [('19_fill_Sr_qHP_50pct', S8, 'Sr_qHP_50pct')] +
                 [(f'{20 + i}_spin_Na_qHP_{s}', S8, f'Na_qHP_{s}') for i, s in enumerate(('antiparallel', 'nonmagnetic', 'parallel'))], 'README_check.md'))
PACKAGES.append(('C60_tasks_23-35_DPT', [('23_DPT_Sr_qHP', S9, 'Sr_qHP'), ('24_DPT_Ca50_qHP', S9, 'Ca_qHP_50pct')], 'README_dpt.md'))
out = os.path.abspath(sys.argv[1]); only = sys.argv[2:]
for name, tasks, readme in PACKAGES:
    if only and name not in only:
        continue
    top = f'{out}/{name}'
    if os.path.exists(top):
        sys.exit(f'{top} exists; choose another folder')
    for new, stage, old in tasks:
        shutil.copytree(f'{INP}/{stage}/{old}', f'{top}/{new}', ignore=shutil.ignore_patterns('POTCAR', 'WAVECAR', 'CHGCAR', 'OUTCAR', 'run_retry_1b.slurm'))
        retry = f'{INP}/{stage}/{old}/run_retry_1b.slurm'
        if name.startswith('C60_next') and os.path.exists(retry):
            shutil.copy(retry, f'{top}/{new}/run.slurm'); shutil.rmtree(f'{top}/{new}/1_scf')
    for f in ('common.sh', '1_prepare.sh', '2_submit.sh', '3_check.sh', '4_collect.sh', 'cage_weights.py', 'summary.py'):
        shutil.copy(f'{HERE}/{f}', top)
    if S9 in [stage for _, stage, _ in tasks]: shutil.copy(f'{HERE}/make_dpt.py', top)
    shutil.copy(f'{HERE}/{readme}', f'{top}/README.md')
    with zipfile.ZipFile(f'{top}.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for d, _, fs in sorted(os.walk(top)):
            for f in sorted(fs):
                z.write(f'{d}/{f}', os.path.relpath(f'{d}/{f}', out))
    print(f'{top}.zip', os.path.getsize(f'{top}.zip') // 1024, 'kB')
