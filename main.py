import subprocess
import sys
from pathlib import Path
from datetime import datetime

project_dir = Path(__file__).resolve().parent

def run_pipeline():
    print("Gans pipeline started:", datetime.now())

    for script in ["weather.py", "flights.py"]:
        print(f"\nRunning {script}...")

        subprocess.run(
            [sys.executable, str(project_dir / script)],
            cwd=project_dir,
            check=True
        )

    print("\nGans pipeline completed successfully!")
    print("Finished:", datetime.now())

if __name__ == "__main__":
    run_pipeline()