#!/usr/bin/env python3
"""Zip of all calculations still to be run, one numbered folder per job.
    python3 inputs/task_package/make_package.py OUTPUT_FOLDER
Inputs are copied unchanged from transport_stage5_inputs and transport_stage6_dpt_inputs.
"""
import os, shutil, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); INP = os.path.dirname(HERE); NAME = 'C60_tasks_2026-12-25'
S5, S6 = 'transport_stage5_inputs', 'transport_stage6_dpt_inputs'
TASKS = [('01_DPT_Sr_qTP2', S6, 'Sr_qTP2'), ('02_DPT_Ca_qTP2', S6, 'Ca_qTP2'), ('03_hessian_Sr_qTP2', S5, '2_hessian_Sr_qTP2'),
         ('04_hessian_Ca_qTP2', S5, '2_hessian_Ca_qTP2'), ('05_hessian_Ba_qTP2', S5, '2_hessian_Ba_qTP2'),
         ('06_SCF_DOS_Ba50_zigzag', S5, '1_Ba50_zigzag_2x1'), ('07_SCF_DOS_Ba50_double_rows', S5, '1_Ba50_double_rows_1x2'),
         ('08_DPT_Ba50_qHP', S6, 'Ba_qHP_50pct')]
out = os.path.abspath(sys.argv[1]); top = f'{out}/{NAME}'
if os.path.exists(top):
    sys.exit(f'{top} exists; choose another folder')
for new, stage, old in TASKS:
    shutil.copytree(f'{INP}/{stage}/{old}', f'{top}/{new}', ignore=shutil.ignore_patterns('POTCAR', 'WAVECAR', 'CHGCAR', 'OUTCAR'))
for f in ('README.md', 'common.sh', '1_prepare.sh', '2_submit.sh', '3_check.sh', '4_collect.sh'):
    shutil.copy(f'{HERE}/{f}', top)
with zipfile.ZipFile(f'{out}/{NAME}.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for d, _, fs in sorted(os.walk(top)):
        for f in sorted(fs):
            z.write(f'{d}/{f}', os.path.relpath(f'{d}/{f}', out))
print(f'{out}/{NAME}.zip', os.path.getsize(f'{out}/{NAME}.zip') // 1024, 'kB')
