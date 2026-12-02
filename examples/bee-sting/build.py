#!/usr/bin/env python3
"""Arı sokması (40 s): python3 build.py spec.json [--snap t1,t2,...]"""
import subprocess, sys, os
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'kit'))
import anim
HF = os.environ.get('HF_BIN', '/tmp/hf/node_modules/.bin/hyperframes')
if os.path.exists(HF):      # a local install (npx can fail behind restricted networks)
    anim.hyperframes = lambda *a: subprocess.run([HF, *map(str, a)], capture_output=True, text=True)
anim.build(HERE / 'bee.html', {'caps': [], 'template': 'bee.html'}, duration=lambda s: 40.0, three=True)
