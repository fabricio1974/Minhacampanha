# Fecha o atlas feito por figuras_magicas.mjs: python3 ferramentas/colar_magicas.py pasta
import sys, shutil
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parent.parent; p = Path(sys.argv[1]); A = Image.open(p / 'atlas.png').convert('RGBA')
A.save(R / 'assets/arvores.webp', quality=88, method=6, alpha_quality=92); shutil.copy(p / 'arvores.json', R / 'assets/arvores.json'); print((R / 'assets/arvores.webp').stat().st_size)
