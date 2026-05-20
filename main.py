"""
Point d'entrée principal de GestCredit Pro.
Vérifie la licence avant de lancer l'application.
"""

import sys
import os

# Permettre les imports depuis le même dossier (mode PyInstaller)
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from license_manager import is_activated
from activation import ActivationWindow
from app import CreditManagerApp


def main():
    if not is_activated():
        # Afficher l'écran d'activation
        win = ActivationWindow()
        win.mainloop()
        if not win.activated:
            # L'utilisateur a fermé sans activer
            sys.exit(0)

    # Lancer l'application principale
    app = CreditManagerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
