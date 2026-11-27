"""Print the Google Drive connector file reference (sha256:<hash>:<absolute path>) for a file in out/.

  .venv/bin/python tools/file_ref.py out/<file>
"""
import hashlib, sys
from _paths import inside

p = inside(sys.argv[1], 'out')
print(f'sha256:{hashlib.sha256(p.read_bytes()).hexdigest()}:{p}  ({p.stat().st_size / 1e6:.1f} MB)')
