#!/usr/bin/env python3
"""next_step.py - there is only one command."""
import os
from common import *
r = os.path.join(WORK, "RESULT.md")
print(open(r).read() if os.path.exists(r) else "")
print("RUN: python scripts/auto.py   (again after every AI ACTION, until it prints AUTO DONE)")
