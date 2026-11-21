"""Wykonaj niezależne analizy SPICE. Użycie: python uruchom_spice.py [ścieżka_ngspice]."""
from pathlib import Path
import subprocess
import shutil
import sys

BASE = Path(__file__).resolve().parents[1]
SIM = BASE / 'symulacje'
SIM.mkdir(exist_ok=True)
NG = sys.argv[1] if len(sys.argv) > 1 else shutil.which('ngspice')
if not NG:
    raise SystemExit('Brak ngspice. Podaj ścieżkę do programu jako argument.')

HEADER = '.options reltol=1e-10 abstol=1e-14 vntol=1e-12\n'
SETTINGS = 'set noaskquit\nset wr_singlescale\nset wr_vecnames\nset numdgt=16\n'
dc = '''Iin 0 1 DC 1m
Vs1 1 p1 0
R1 p1 2 5000
Vs2 2 p2 0
R2 p2 0 5368.3
Vs3 2 p3 0
R3 p3 3 8000
Vs4 3 p4 0
R4 p4 0 2000
'''
circuits = {
'4_1_4_2_dc': 'KPiRUE LAB1 DC operating point and sweep\n' + HEADER + dc + '.control\n' + SETTINGS + '''op
wrdata 4_1_op.txt v(1) v(2) v(3) i(Vs1) i(Vs2) i(Vs3) i(Vs4)
write 4_1_op.raw all
dc Iin 0 0.02 0.0005
wrdata 4_2_sweep.txt v(1) v(2) v(3)
write 4_2_sweep.raw all
quit
.endc
.end
''',
'4_3_mna': 'KPiRUE LAB1 MNA controlled source\n' + HEADER + dc + '''VIV 2 1 DC 5
Edep 3 0 3 2 0.5
.control
''' + SETTINGS + '''op
wrdata 4_3_op.txt v(1) v(2) v(3) i(VIV) i(Edep) i(Vs1) i(Vs2) i(Vs3) i(Vs4)
write 4_3_op.raw all
quit
.endc
.end
''',
'4_4_ac': 'KPiRUE LAB1 AC sweep E1=5V per source script\n' + HEADER + '''VE1 1 0 DC 0 AC 5 0
VE2 2 4 DC 0 AC 2 0
VsR1 1 p1 0
R1 p1 2 470
VsL3 2 p2 0
L3 p2 3 120m
VsR3 3 p3 0
R3 p3 5 5368.3
VsL4 4 p4 0
L4 p4 5 80m
VsC5 4 p5 0
C5 p5 0 2.2u
VsR5 5 p6 0
R5 p6 0 1000
.control
''' + SETTINGS + '''ac dec 101 10 10000
wrdata 4_4_ac.txt v(1) v(2) v(3) v(4) v(5) i(VE1) i(VE2) i(VsR1) i(VsL3) i(VsR3) i(VsL4) i(VsC5) i(VsR5)
write 4_4_ac.raw all
quit
.endc
.end
'''}
version = subprocess.run([NG, '--version'], capture_output=True, text=True)
(SIM/'wersja_ngspice.txt').write_text(version.stdout + version.stderr)
for name, content in circuits.items():
    path = SIM / f'{name}.cir'
    path.write_text(content)
    run = subprocess.run([NG, '-b', path.name], cwd=SIM, capture_output=True, text=True)
    (SIM/f'{name}.log').write_text(run.stdout+run.stderr)
    if run.returncode or 'Error:' in run.stderr:
        raise RuntimeError(f'{name}: sprawdź log symulacji')
    print(name, 'OK')
