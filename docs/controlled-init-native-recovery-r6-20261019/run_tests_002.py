"""Explicit isolated-interpreter source path; first import failure retained."""
import runpy,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'native-execution')]
runpy.run_path(str(HERE/'test_precision.py'),run_name='__main__')
