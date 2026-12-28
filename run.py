"""One command bootstrap: python run.py (installs pinned requirements in .venv)."""
import sys, subprocess, os, venv
from pathlib import Path
root=Path(__file__).resolve().parent;os.chdir(root)
if "--no-install" in sys.argv:
    sys.argv.remove("--no-install")
    from app.server import main
    main()
else:
    env=root/".venv"
    exe=env/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    if not exe.exists(): venv.EnvBuilder(with_pip=True).create(env)
    stamp=env/".requirements-ok"
    req=(root/"requirements.txt").read_bytes()
    if not stamp.exists() or stamp.read_bytes()!=req:
        subprocess.check_call([str(exe),"-m","pip","install","-r","requirements.txt"])
        stamp.write_bytes(req)
    subprocess.call([str(exe),"-m","app.server",*sys.argv[1:]])
