"""
Point d'entrée principal pour DNSchecker
"""

import os
import sys
import tkinter as tk

# Ajouter le répertoire src au path pour les imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from gui import DNSPropagationGUI  # noqa: E402


def main():
    """Fonction principale"""
    root = tk.Tk()
    DNSPropagationGUI(root)  # L'app est attachée à root
    root.mainloop()


if __name__ == "__main__":
    main()
