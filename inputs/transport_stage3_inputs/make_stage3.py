#!/usr/bin/env python3
"""Generate the transport stage-3 inputs.

usage (from the repository root): python3 inputs/transport_stage3_inputs/make_stage3.py

  hse_gap/                 qHP_pristine (resubmit) + Ca/Ba 50 % (from the round-5 relaxed CONTCARs)
  bands_50pct/             Ca/Ba 50 %: SCF then band path in one job (self-contained)
  partial_filling_rerun/   25 % and 75 % Ca/Ba with long-cell mixing (AMIN = 0.01, AMIX = 0.1, NELMDL = -12)
  adp_strain/              ADP strain series for the thermoelectric candidates Ca@qHP and Ba@qHP (100 %)
"""
import os, re, shutil
import numpy as np

R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = f'{R}/transport_stage3_inputs'
S1, S2, R5 = f'{R}/transport_stage1_inputs', f'{R}/transport_stage2_inputs', f'{R}/../calculations/round5_2026-12-18/calculations'
POT = {'C': 'C', 'Ca': 'Ca_sv', 'Ba': 'Ba_sv'}
SLURM = open(f'{S1}/qHP_pristine/1_scf/run.slurm').read()


def clean_poscar(src, title):
    """CONTCAR -> POSCAR: drop the velocity block, wrap in-plane fractional coordinates."""
    L = open(src).read().split('\n')
    n = [int(x) for x in L[6].split()]
    i = 7 + (L[7].strip()[0] in 'sS')
    assert L[i].strip()[0] in 'dD'
    F = np.array([[float(x) for x in L[i + 1 + j].split()[:3]] for j in range(sum(n))])
    F[:, :2] %= 1.0
    return '\n'.join([title] + L[1:7] + ['Direct'] + ['  %.12f  %.12f  %.12f' % tuple(r) for r in F]) + '\n', L[5].split()


def slurm(job, body=None, pre=''):
    s = re.sub(r'#SBATCH -J .*', f'#SBATCH -J {job}', SLURM)
    if body is not None:
        s = re.sub(r'mpirun -np .*\n', body, s)
    elif pre:
        s = s.replace('mpirun -np', pre + 'mpirun -np')
    return s


def setsys(t, name):
    return re.sub(r'^SYSTEM = .*$', f'SYSTEM = {name}', t, flags=re.M)


def kp(mesh):
    return f'Gamma-centred\n0\nGamma\n{mesh}\n0 0 0\n'


def write(d, files):
    os.makedirs(d, exist_ok=True)
    for name, txt in files.items():
        open(f'{d}/{name}', 'w').write(txt)


MPI = re.search(r'mpirun -np .*\n', SLURM).group(0)
count = {}

# ---------------------------------------------------------------- 1. HSE gaps
hse = open(f'{S1}/qHP_pristine/5_hse_gap_optional/INCAR').read()
assert 'VDW_A1' in hse
d = f'{OUT}/hse_gap/qHP_pristine'
os.makedirs(d, exist_ok=True)
for f in ('INCAR', 'KPOINTS', 'POSCAR', 'POTCAR_SPEC'):
    shutil.copy(f'{S1}/qHP_pristine/5_hse_gap_optional/{f}', d)
open(f'{d}/run.slurm', 'w').write(slurm('qHP_hse_rerun'))
for M in ('Ca', 'Ba'):
    pos, el = clean_poscar(f'{R5}/filling_50pct/{M}_qHP_50pct/1_relax/CONTCAR', f'{M}_qHP_50pct relaxed (round 5)')
    write(f'{OUT}/hse_gap/{M}_qHP_50pct', {'POSCAR': pos, 'INCAR': setsys(hse, f'{M}_qHP_50pct_hse_gap'),
                                            'KPOINTS': kp('4 3 1'), 'POTCAR_SPEC': '\n'.join(POT[e] for e in el) + '\n',
                                            'run.slurm': slurm(f'{M}50_hse')})
count['hse_gap'] = 3

# ---------------------------------------------------------------- 2. band paths for 50 %
scf = open(f'{S1}/Ca_qHP/1_scf/INCAR').read()
scf = re.sub(r'^LAECHG = .*\n', '', scf, flags=re.M)
band = open(f'{S1}/Ca_qHP/2_bands/INCAR').read()
band = re.sub(r'^NBANDS = \d+', 'NBANDS = 336', band, flags=re.M)
band = band.replace('ICHARG = 11               ! needs ../1_scf/CHGCAR', 'ICHARG = 11               ! CHGCAR from the SCF step of the same job')
kline = open(f'{S1}/Ca_qHP/2_bands/KPOINTS').read()
body = ('cp INCAR.scf INCAR; cp KPOINTS.scf KPOINTS\n' + MPI +
        'mkdir -p scf && cp OUTCAR OSZICAR EIGENVAL vasprun.xml vasp.log scf/\n'
        'cp INCAR.band INCAR; cp KPOINTS.band KPOINTS\n' + MPI)
for M in ('Ca', 'Ba'):
    pos, el = clean_poscar(f'{R5}/filling_50pct/{M}_qHP_50pct/1_relax/CONTCAR', f'{M}_qHP_50pct relaxed (round 5)')
    write(f'{OUT}/bands_50pct/{M}_qHP_50pct', {
        'POSCAR': pos, 'POTCAR_SPEC': '\n'.join(POT[e] for e in el) + '\n',
        'INCAR.scf': setsys(scf, f'{M}_qHP_50pct_scf'), 'KPOINTS.scf': kp('8 6 1'),
        'INCAR.band': setsys(band, f'{M}_qHP_50pct_bands'), 'KPOINTS.band': kline,
        'run.slurm': slurm(f'{M}50_bands', body=body)})
count['bands_50pct'] = 2

# ---------------------------------------------------------------- 3. 25 % / 75 % reruns with long-cell mixing
MIX = ('AMIN = 0.01               ! long 2x1 cell (a = 18.4 A): damp charge sloshing\n'
       'AMIX = 0.1\nBMIX = 1.0\nNELMDL = -12              ! 12 non-self-consistent start-up steps\n'
       '! if the SCF still diverges: ALGO = All, TIME = 0.2 (and remove AMIN/AMIX/BMIX)\n')
n = 0
for pct in (25, 75):
    for M in ('Ca', 'Ba'):
        src = f'{S2}/partial_filling_{pct}pct/{M}_qHP_{pct}pct'
        for step in ('1_relax', '2_scf', '3_dense_dos_boltztrap'):
            d = f'{OUT}/partial_filling_rerun/{pct}pct/{M}_qHP_{pct}pct/{step}'
            os.makedirs(d, exist_ok=True)
            for f in ('POSCAR', 'KPOINTS', 'POTCAR_SPEC', 'run.slurm'):
                shutil.copy(f'{src}/{step}/{f}', d)
            inc = open(f'{src}/{step}/INCAR').read()
            if step != '3_dense_dos_boltztrap':      # the dense run is non-self-consistent (ICHARG = 11)
                inc = inc.replace('NELM = 300\n', 'NELM = 300\n' + MIX)
                assert 'AMIN' in inc
            open(f'{d}/INCAR', 'w').write(inc)
            n += 1
count['partial_filling_rerun'] = n

# ---------------------------------------------------------------- 4. ADP strain series for Ca/Ba@qHP (100 %)
n = 0
for M in ('Ca', 'Ba'):
    base = f'{S1}/{M}_qHP'
    L = open(f'{base}/1_scf/POSCAR').read().split('\n')
    common = re.sub(r'^SYSTEM = .*\n', '', open(f'{base}/1_scf/INCAR').read(), flags=re.M)
    common = re.sub(r'^(IBRION|NSW|LCHARG|LAECHG|LWAVE|LORBIT|EDIFF|ISMEAR|SIGMA) = .*\n', '', common, flags=re.M)
    relax = common + ('ISMEAR = 0\nSIGMA = 0.02\nEDIFF = 1E-6\nIBRION = 2\nPOTIM = 0.3\n'
                      'ISIF = 2                  ! ions relax at fixed strained cell\nNSW = 200\nEDIFFG = -0.01\n'
                      'LCHARG = .FALSE.\nLWAVE = .FALSE.\n')
    static = common + ('ISMEAR = 0\nSIGMA = 0.02\nEDIFF = 1E-6\nIBRION = -1\nNSW = 0\n'
                       'LVHAR = .TRUE.            ! LOCPOT: vacuum level for band-edge alignment\n'
                       'LCHARG = .FALSE.\nLWAVE = .FALSE.\n')
    for dr in ('x', 'y'):
        for e in (-1.0, -0.5, 0.0, 0.5, 1.0):
            if e == 0.0 and dr == 'y':
                continue
            tag = 'eps_0' if e == 0.0 else f'{dr}_{e:+.1f}pct'.replace('+', 'p').replace('-', 'm')
            lat = [list(map(float, L[i].split())) for i in (2, 3, 4)]
            ax = 0 if dr == 'x' else 1
            lat[ax] = [v * (1 + e / 100) for v in lat[ax]]
            P = [f'{M}_qHP strain {tag}', L[1]] + ['  %18.12f %18.12f %18.12f' % tuple(v) for v in lat] + L[5:]
            for step, inc, k in (('1_relax', relax, '4 3 1'), ('2_static', static, '8 6 1')):
                d = f'{OUT}/adp_strain/{M}_qHP/{tag}/{step}'
                write(d, {'POSCAR': '\n'.join(P), 'INCAR': f'SYSTEM = {M}_qHP_{tag}_{step}\n' + inc,
                          'KPOINTS': kp(k), 'POTCAR_SPEC': f'C\n{POT[M]}\n',
                          'run.slurm': slurm(f'adp_{M}_{tag}_{step[0]}',
                                             pre='cp ../1_relax/CONTCAR POSCAR\n' if step == '2_static' else '')})
                n += 1
count['adp_strain'] = n
for f in ('adp_analysis.py', 'combine_btp2_adp.py'):
    shutil.copy(f'{S2}/adp_strain/{f}', f'{OUT}/adp_strain/{f}')
shutil.copytree(f'{S2}/boltztrap2', f'{OUT}/boltztrap2', dirs_exist_ok=True,
                ignore=shutil.ignore_patterns('results', '__pycache__'))
print(count, 'total VASP jobs:', sum(count.values()))
