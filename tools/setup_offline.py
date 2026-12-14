"""为离线分析创建独立环境。"""
import os
from pathlib import Path
import subprocess
import venv


def main():
    root = Path(__file__).resolve().parents[1]
    target = root / ".venv-pcap"
    if target.exists() and not (target / "pyvenv.cfg").is_file():
        raise SystemExit(f"目录已存在且不是虚拟环境，请检查 {target}")
    venv.create(target, with_pip=True)
    python = target / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    subprocess.run([python, "-m", "pip", "install", "--only-binary=:all:", "dpkt==1.9.8"], check=True)
    subprocess.run([python, "-m", "unittest", "discover", "-s", "tests"], cwd=root, check=True)


if __name__ == "__main__":
    main()
