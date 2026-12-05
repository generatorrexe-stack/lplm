#!/usr/bin/env python3
"""
HERLES 3.0 — Launcher
Ejecuta la GUI o la versión de terminal.
Uso:
    python run.py          → GUI (PyQt6)
    python run.py --cli    → Terminal (Rich)
"""

import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

if "--cli" in sys.argv:
    from main import main
    main()
else:
    from gui import main
    main()
