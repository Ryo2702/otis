"""Run one saved-file stage in a background Blender process."""
from pathlib import Path
import os
import sys
import traceback

status = 0
try:
    stage = Path(sys.argv[sys.argv.index('--') + 1])
    exec(compile(stage.read_text(), str(stage), 'exec'), {'__name__': '__main__'})
except Exception:
    traceback.print_exc()
    status = 1
finally:
    # Blender hangs in this sandbox's audio shutdown even with -noaudio.
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(status)
