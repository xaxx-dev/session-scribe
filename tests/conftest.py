import sys
from pathlib import Path

# Let tests import modules from the project root (e.g. `import transcribe`).
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
