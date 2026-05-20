"""
Script de conversion PNG -> ICO pour la compilation Windows.
Appelé automatiquement par build_windows.bat
"""
import sys
try:
    from PIL import Image
except ImportError:
    print("ERREUR: Pillow non installe. Lancez: pip install pillow")
    sys.exit(1)

try:
    img = Image.open("icon.png").convert("RGBA")
    sizes = [(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)]
    imgs = [img.resize(s, Image.LANCZOS) for s in sizes]
    imgs[0].save("icon.ico", format="ICO", sizes=sizes, append_images=imgs[1:])
    print("  -> icon.ico cree avec succes")
    sys.exit(0)
except FileNotFoundError:
    print("ERREUR: icon.png introuvable dans le dossier courant.")
    sys.exit(1)
except Exception as e:
    print(f"ERREUR: {e}")
    sys.exit(1)
