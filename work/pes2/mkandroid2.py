# mkandroid2.py: rebuild only the PES2-family Android all-in-one files (the android() step of mkrelease2.py)
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
src=open(REPO+'/work/pes2/mkrelease2.py').read()
ns={'__name__':'mkrelease2_part','__file__':REPO+'/work/pes2/mkrelease2.py'}; exec(src[:src.index('def wrap(')],ns)
for g in ns['G']: print(ns['android'](g))
