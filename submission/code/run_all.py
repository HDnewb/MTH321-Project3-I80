"""Run from any working directory. Offline. See README.md."""
from pathlib import Path
import os, sys, platform, time
os.chdir(Path(__file__).resolve().parent)
os.environ.setdefault("MPLBACKEND","Agg")
Path("../figures").mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR",str(Path('outputs/.mpl').resolve()))
import numpy, pandas, matplotlib
import checks, benchmarks, replay
start=time.perf_counter()
print(platform.system(),platform.machine(),sys.version.split()[0],numpy.__version__,pandas.__version__,matplotlib.__version__)
checks.main()
benchmarks.main()
replay.main()
import audit
audit.main()
import plots
plots.main()
print('Runtime in seconds',round(time.perf_counter()-start,2))

import additional_figures
additional_figures.main()
print("Additional figures exported.")
import diagnostics
diagnostics.main()
for image in list(Path('outputs').glob('*.png')) + list(Path('outputs').glob('*.gif')):
    image.replace(Path('../figures') / image.name)
import verify_scores
verify_scores.main()
import overview
overview.main()
print("PASS: complete. Tables in code/outputs and figures in figures/.")
