"""Rebuild both episode folds from the stored measurements and visual references."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def main():
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="2")
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    with TemporaryDirectory() as workspace:
        for folder in ("features", "annotations"):
            for f in (ROOT / "data" / folder).iterdir():
                if f.is_file():
                    shutil.copyfile(f, Path(workspace) / f.name)
        for module in ("episodes_ml.py", "compare.py"):
            subprocess.run(
                [sys.executable, str(ROOT / "src" / module)],
                cwd=workspace,
                env=env,
                check=True,
            )
        for name in (
            "results.json",
            "labels11.csv",
            "labels12.csv",
            "timeline11.csv",
            "timeline12.csv",
        ):
            shutil.copyfile(Path(workspace) / name, out / name)
    print("Rebuilt tables in", out)


if __name__ == "__main__":
    main()
