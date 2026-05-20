"""
Écran d'activation de licence GestCredit Pro.
Affiché au premier lancement ou si la licence est invalide/expirée.
"""

import tkinter as tk
from tkinter import messagebox
import webbrowser
from license_manager import (activate, get_hardware_id, get_license_info,
                              is_activated, generate_license_key)

# ─── Palette (identique à app.py) ────────────────────────────────────────────
BG_DARK    = "#0f1117"
BG_CARD    = "#1a1d27"
BG_CARD2   = "#22263a"
ACCENT     = "#4f8ef7"
SUCCESS    = "#4fca7a"
DANGER     = "#f74f6a"
TEXT_MAIN  = "#e8eaf0"
TEXT_MUTED = "#7a7f9a"
BORDER     = "#2e3150"
ACCENT2    = "#f7a04f"

FONT_TITLE  = ("Segoe UI", 20, "bold")
FONT_HEADER = ("Segoe UI", 12, "bold")
FONT_BODY   = ("Segoe UI", 11)
FONT_SMALL  = ("Segoe UI", 9)
FONT_MONO   = ("Consolas", 11)


class ActivationWindow(tk.Tk):
    """Fenêtre d'activation lancée si pas de licence valide."""

    def __init__(self):
        super().__init__()
        self.title("GestCredit Pro — Activation")
        self.geometry("560x790")
        self.resizable(False, False)
        self.configure(bg=BG_DARK)
        self.activated = False
        self._build()

    def _build(self):
        # ── Logo / titre ──
        tk.Label(self, text="💼", font=("Segoe UI", 42), bg=BG_DARK,
                 fg=ACCENT).pack(pady=(32, 0))
        tk.Label(self, text="GestCredit Pro", font=FONT_TITLE,
                 bg=BG_DARK, fg=TEXT_MAIN).pack()
        tk.Label(self, text="Logiciel de Crédit & Acompte pour Commerçants",
                 font=FONT_SMALL, bg=BG_DARK, fg=TEXT_MUTED).pack(pady=(2, 20))

        # ── Carte activation ──
        card = tk.Frame(self, bg=BG_CARD, padx=28, pady=22,
                        highlightthickness=1, highlightbackground=BORDER)
        card.pack(fill="x", padx=32)

        tk.Label(card, text="🔑 Activation du logiciel", font=FONT_HEADER,
                 bg=BG_CARD, fg=ACCENT).pack(anchor="w")
        tk.Label(card,
                 text="Ce logiciel est protégé. Entrez votre clé de licence pour continuer.",
                 font=FONT_SMALL, bg=BG_CARD, fg=TEXT_MUTED,
                 wraplength=460, justify="left").pack(anchor="w", pady=(4, 14))

        # ID Machine
        hw = get_hardware_id()
        hw_frame = tk.Frame(card, bg=BG_CARD2, padx=10, pady=8,
                            highlightthickness=1, highlightbackground=BORDER)
        hw_frame.pack(fill="x", pady=(0, 14))
        tk.Label(hw_frame, text="Votre ID Machine (à communiquer à votre revendeur) :",
                 font=FONT_SMALL, bg=BG_CARD2, fg=TEXT_MUTED).pack(anchor="w")
        hw_row = tk.Frame(hw_frame, bg=BG_CARD2)
        hw_row.pack(fill="x", pady=(4, 0))
        tk.Label(hw_row, text=hw, font=FONT_MONO, bg=BG_CARD2,
                 fg=ACCENT).pack(side="left")
        tk.Button(hw_row, text="📋 Copier", font=FONT_SMALL, bg=BG_DARK,
                  fg=TEXT_MUTED, relief="flat", padx=8, pady=2, cursor="hand2",
                  command=lambda: self._copy(hw)).pack(side="right")

        # Champ nom
        tk.Label(card, text="Votre nom / raison sociale :", font=FONT_BODY,
                 bg=BG_CARD, fg=TEXT_MUTED).pack(anchor="w")
        self.name_var = tk.StringVar()
        tk.Entry(card, textvariable=self.name_var, font=FONT_BODY,
                 bg=BG_CARD2, fg=TEXT_MAIN, insertbackground=ACCENT,
                 relief="flat", highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=ACCENT).pack(fill="x", ipady=6, pady=(2, 10))

        # Champ clé
        tk.Label(card, text="Clé de licence (XXXXX-XXXXX-XXXXX-XXXXX) :",
                 font=FONT_BODY, bg=BG_CARD, fg=TEXT_MUTED).pack(anchor="w")
        self.key_var = tk.StringVar()
        self.key_var.trace("w", self._format_key)
        key_entry = tk.Entry(card, textvariable=self.key_var, font=FONT_MONO,
                             bg=BG_CARD2, fg=ACCENT, insertbackground=ACCENT,
                             relief="flat", highlightthickness=1,
                             highlightbackground=BORDER, highlightcolor=ACCENT)
        key_entry.pack(fill="x", ipady=8, pady=(2, 14))

        # Bouton activer
        tk.Button(card, text="✅ Activer le logiciel", font=FONT_BODY,
                  bg=SUCCESS, fg="white", relief="flat", pady=10,
                  cursor="hand2", command=self._activate).pack(fill="x")

        # Status
        self.status_var = tk.StringVar()
        self.status_label = tk.Label(self, textvariable=self.status_var,
                                      font=FONT_SMALL, bg=BG_DARK, fg=DANGER,
                                      wraplength=480, justify="center")
        self.status_label.pack(pady=(10, 0), padx=32)

        # Footer
        tk.Label(self, text="Pour obtenir votre clé, contactez votre revendeur.",
                 font=FONT_SMALL, bg=BG_DARK, fg=TEXT_MUTED).pack(pady=(16, 4))

    def _copy(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)
        messagebox.showinfo("✅ Copié", "ID Machine copié dans le presse-papiers.")

    def _format_key(self, *args):
        """Auto-formate la clé en XXXXX-XXXXX-XXXXX-XXXXX."""
        raw = self.key_var.get().upper().replace("-", "").replace(" ", "")
        raw = ''.join(c for c in raw if c in "0123456789ABCDEF")
        raw = raw[:20]
        formatted = "-".join(raw[i:i+5] for i in range(0, len(raw), 5))
        # Éviter boucle infinie
        current = self.key_var.get()
        if current != formatted:
            self.key_var.set(formatted)

    def _activate(self):
        name = self.name_var.get().strip()
        key  = self.key_var.get().strip()

        if not name:
            self.status_var.set("⚠ Veuillez entrer votre nom ou raison sociale.")
            self.status_label.config(fg=ACCENT2)
            return
        if len(key.replace("-", "")) < 20:
            self.status_var.set("⚠ Veuillez entrer une clé de licence complète.")
            self.status_label.config(fg=ACCENT2)
            return

        ok, msg = activate(key, name)
        if ok:
            self.status_var.set("")
            messagebox.showinfo("✅ Activation réussie",
                                f"Bienvenue, {msg} !\nGestCredit Pro est maintenant activé sur cet ordinateur.")
            self.activated = True
            self.destroy()
        else:
            self.status_var.set(f"❌ {msg}")
            self.status_label.config(fg=DANGER)


class LicenseInfoDialog(tk.Toplevel):
    """Dialogue d'info licence accessible depuis l'app principale."""

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Informations de licence")
        self.configure(bg=BG_DARK)
        self.resizable(False, False)
        self.grab_set()

        info = get_license_info()

        tk.Label(self, text="🔑 Licence GestCredit Pro", font=FONT_HEADER,
                 bg=BG_DARK, fg=ACCENT).pack(pady=(20, 10), padx=30)

        card = tk.Frame(self, bg=BG_CARD, padx=20, pady=16,
                        highlightthickness=1, highlightbackground=BORDER)
        card.pack(fill="x", padx=24, pady=(0, 16))

        rows = [
            ("Titulaire",        info.get("name", "—")),
            ("ID Machine",       info.get("hw", "—")),
            ("Activée le",       info.get("activated", "—")),
            ("Validité",         info.get("expiry", "—")),
        ]
        for label, value in rows:
            row = tk.Frame(card, bg=BG_CARD)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=f"{label} :", width=14, anchor="e",
                     font=FONT_BODY, bg=BG_CARD, fg=TEXT_MUTED).pack(side="left")
            tk.Label(row, text=value, font=FONT_MONO,
                     bg=BG_CARD, fg=TEXT_MAIN).pack(side="left", padx=8)

        tk.Button(self, text="Fermer", font=FONT_BODY, bg=BG_CARD2,
                  fg=TEXT_MUTED, relief="flat", padx=20, pady=6,
                  cursor="hand2", command=self.destroy).pack(pady=(0, 16))


# ─── Outil vendeur : générer une clé ────────────────────────────────────────
class KeyGeneratorWindow(tk.Tk):
    """Interface de génération de clés pour le vendeur/revendeur."""

    def __init__(self):
        super().__init__()
        self.title("GestCredit Pro — Générateur de Licences")
        self.geometry("540x490")
        self.resizable(False, False)
        self.configure(bg=BG_DARK)
        self._build()

    def _build(self):
        tk.Label(self, text="🔑 Générateur de Licences", font=FONT_TITLE,
                 bg=BG_DARK, fg=ACCENT).pack(pady=(24, 4))
        tk.Label(self, text="Outil réservé au revendeur — ne pas distribuer",
                 font=FONT_SMALL, bg=BG_DARK, fg=DANGER).pack()

        card = tk.Frame(self, bg=BG_CARD, padx=24, pady=20,
                        highlightthickness=1, highlightbackground=BORDER)
        card.pack(fill="x", padx=28, pady=18)

        fields = [
            ("ID Machine du client :", "hw_var"),
            ("Nom du client :",        "name_var"),
            ("Jours validité (0=∞) :", "days_var"),
        ]
        self.hw_var   = tk.StringVar()
        self.name_var = tk.StringVar()
        self.days_var = tk.StringVar(value="0")

        for label, attr in fields:
            row = tk.Frame(card, bg=BG_CARD)
            row.pack(fill="x", pady=5)
            tk.Label(row, text=label, width=24, anchor="e", font=FONT_BODY,
                     bg=BG_CARD, fg=TEXT_MUTED).pack(side="left")
            tk.Entry(row, textvariable=getattr(self, attr), font=FONT_MONO,
                     bg=BG_CARD2, fg=TEXT_MAIN, insertbackground=ACCENT,
                     relief="flat", highlightthickness=1,
                     highlightbackground=BORDER, highlightcolor=ACCENT,
                     width=24).pack(side="left", padx=8, ipady=5)

        tk.Button(card, text="⚙ Générer la clé", font=FONT_BODY,
                  bg=ACCENT, fg="white", relief="flat", pady=8,
                  cursor="hand2", command=self._generate).pack(fill="x", pady=(12, 0))

        res_frame = tk.Frame(self, bg=BG_CARD2, padx=16, pady=12,
                             highlightthickness=1, highlightbackground=BORDER)
        res_frame.pack(fill="x", padx=28)

        tk.Label(res_frame, text="Clé générée :", font=FONT_SMALL,
                 bg=BG_CARD2, fg=TEXT_MUTED).pack(anchor="w")
        self.result_var = tk.StringVar(value="—")
        result_row = tk.Frame(res_frame, bg=BG_CARD2)
        result_row.pack(fill="x", pady=(4, 0))
        tk.Label(result_row, textvariable=self.result_var, font=("Consolas", 15, "bold"),
                 bg=BG_CARD2, fg=SUCCESS).pack(side="left")
        tk.Button(result_row, text="📋 Copier", font=FONT_SMALL, bg=BG_DARK,
                  fg=TEXT_MUTED, relief="flat", padx=8, pady=2, cursor="hand2",
                  command=self._copy).pack(side="right")

    def _generate(self):
        hw   = self.hw_var.get().strip().upper()
        name = self.name_var.get().strip()
        try:
            days = int(self.days_var.get().strip() or "0")
        except ValueError:
            days = 0
        if not hw or not name:
            messagebox.showwarning("Attention", "Remplissez tous les champs.")
            return
        import time
        expiry = int(time.time()) + days * 86400 if days > 0 else 0
        key = generate_license_key(hw, name, days)
        self.result_var.set(key)

    def _copy(self):
        key = self.result_var.get()
        if key != "—":
            self.clipboard_clear()
            self.clipboard_append(key)
            messagebox.showinfo("✅", "Clé copiée dans le presse-papiers.")


if __name__ == "__main__":
    # Mode générateur de clés (vendeur)
    app = KeyGeneratorWindow()
    app.mainloop()
