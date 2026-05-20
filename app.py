import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
from datetime import datetime
import json
import os
from sms_service import SMSService
from database import Database

# ─── Couleurs et styles ──────────────────────────────────────────────────────
BG_DARK    = "#0f1117"
BG_CARD    = "#1a1d27"
BG_CARD2   = "#22263a"
ACCENT     = "#4f8ef7"
ACCENT2    = "#f7a04f"
SUCCESS    = "#4fca7a"
DANGER     = "#f74f6a"
TEXT_MAIN  = "#e8eaf0"
TEXT_MUTED = "#7a7f9a"
BORDER     = "#2e3150"

FONT_TITLE  = ("Segoe UI", 22, "bold")
FONT_HEADER = ("Segoe UI", 13, "bold")
FONT_BODY   = ("Segoe UI", 11)
FONT_SMALL  = ("Segoe UI", 9)
FONT_MONO   = ("Consolas", 10)


class CreditManagerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("💼 GestCredit Pro — Logiciel Commerçant")
        self.geometry("1300x750")
        self.minsize(1000, 650)
        self.configure(bg=BG_DARK)

        self.db  = Database("credit_manager.db")
        self.sms = SMSService()

        self._build_ui()
        self.refresh_clients()
        self.refresh_transactions()

    # ─── CONSTRUCTION UI ──────────────────────────────────────────────────────
    def _build_ui(self):
        # ── Barre de titre ──
        header = tk.Frame(self, bg=BG_CARD, height=64)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        tk.Label(header, text="💼 GestCredit Pro", font=FONT_TITLE,
                 bg=BG_CARD, fg=ACCENT).pack(side="left", padx=20, pady=12)
        tk.Label(header, text="Gestion Crédit & Acompte pour Commerçants",
                 font=FONT_BODY, bg=BG_CARD, fg=TEXT_MUTED).pack(side="left", padx=4, pady=12)

        # bouton config SMS
        btn_cfg = tk.Button(header, text="⚙ Config SMS", font=FONT_SMALL,
                            bg=ACCENT, fg="white", relief="flat", padx=12, pady=6,
                            cursor="hand2", command=self.open_sms_config)
        btn_cfg.pack(side="right", padx=16, pady=14)

        # ── Zone principale (2 colonnes) ──
        main = tk.Frame(self, bg=BG_DARK)
        main.pack(fill="both", expand=True, padx=0, pady=0)

        self._build_left_panel(main)
        self._build_right_panel(main)

    # ── Panneau gauche : gestion clients ──
    def _build_left_panel(self, parent):
        frame = tk.Frame(parent, bg=BG_DARK, width=340)
        frame.pack(side="left", fill="y", padx=16, pady=16)
        frame.pack_propagate(False)

        # Titre section
        self._section_label(frame, "👤 Clients")

        # Recherche
        search_row = tk.Frame(frame, bg=BG_DARK)
        search_row.pack(fill="x", pady=(0, 8))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self.refresh_clients())
        entry_search = tk.Entry(search_row, textvariable=self.search_var,
                                font=FONT_BODY, bg=BG_CARD2, fg=TEXT_MAIN,
                                insertbackground=ACCENT, relief="flat",
                                highlightthickness=1, highlightbackground=BORDER,
                                highlightcolor=ACCENT)
        entry_search.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 6))
        tk.Label(search_row, text="🔍", font=FONT_BODY, bg=BG_DARK, fg=TEXT_MUTED).pack(side="left")

        # Liste clients
        list_frame = tk.Frame(frame, bg=BG_CARD, highlightthickness=1,
                              highlightbackground=BORDER)
        list_frame.pack(fill="both", expand=True)
        self.client_listbox = tk.Listbox(list_frame, bg=BG_CARD, fg=TEXT_MAIN,
                                         font=FONT_BODY, selectbackground=ACCENT,
                                         selectforeground="white", activestyle="none",
                                         relief="flat", borderwidth=0)
        self.client_listbox.pack(fill="both", expand=True, padx=2, pady=2)
        self.client_listbox.bind("<<ListboxSelect>>", self.on_client_select)

        # Boutons
        btn_row = tk.Frame(frame, bg=BG_DARK)
        btn_row.pack(fill="x", pady=(10, 0))
        self._btn(btn_row, "➕ Nouveau Client", self.add_client, ACCENT).pack(side="left", expand=True, fill="x", padx=(0, 4))
        self._btn(btn_row, "✏ Modifier", self.edit_client, ACCENT2).pack(side="left", expand=True, fill="x", padx=(4, 0))

        sep = tk.Frame(frame, bg=BORDER, height=1)
        sep.pack(fill="x", pady=10)

        self._section_label(frame, "💳 Solde Client Sélectionné")
        self.balance_label = tk.Label(frame, text="—", font=("Segoe UI", 20, "bold"),
                                      bg=BG_DARK, fg=ACCENT)
        self.balance_label.pack()
        self.balance_info = tk.Label(frame, text="", font=FONT_SMALL,
                                     bg=BG_DARK, fg=TEXT_MUTED)
        self.balance_info.pack()

    # ── Panneau droit : transactions ──
    def _build_right_panel(self, parent):
        frame = tk.Frame(parent, bg=BG_DARK)
        frame.pack(side="left", fill="both", expand=True, padx=(0, 16), pady=16)

        # ── Formulaire ajout transaction ──
        form_card = tk.Frame(frame, bg=BG_CARD, padx=18, pady=14,
                             highlightthickness=1, highlightbackground=BORDER)
        form_card.pack(fill="x", pady=(0, 14))

        self._section_label(form_card, "📦 Enregistrer une Transaction")

        # Ligne 1 : client + type
        row1 = tk.Frame(form_card, bg=BG_CARD)
        row1.pack(fill="x", pady=4)

        tk.Label(row1, text="Client :", font=FONT_BODY, bg=BG_CARD, fg=TEXT_MUTED).pack(side="left")
        self.tx_client_var = tk.StringVar()
        self.tx_client_combo = ttk.Combobox(row1, textvariable=self.tx_client_var,
                                             font=FONT_BODY, state="readonly", width=22)
        self.tx_client_combo.pack(side="left", padx=8)

        tk.Label(row1, text="Type :", font=FONT_BODY, bg=BG_CARD, fg=TEXT_MUTED).pack(side="left", padx=(12, 0))
        self.tx_type_var = tk.StringVar(value="crédit")
        for t in ["crédit", "acompte", "remboursement"]:
            rb = tk.Radiobutton(row1, text=t.capitalize(), variable=self.tx_type_var,
                                value=t, font=FONT_SMALL, bg=BG_CARD, fg=TEXT_MAIN,
                                selectcolor=BG_CARD, activebackground=BG_CARD,
                                activeforeground=ACCENT, indicatoron=False,
                                relief="flat", padx=8, pady=4, cursor="hand2",
                                command=self.update_type_buttons)
            rb.pack(side="left", padx=4)
        self.rb_widgets = row1.winfo_children()[4:]  # les radiobuttons

        # Ligne 2 : montant + produits
        row2 = tk.Frame(form_card, bg=BG_CARD)
        row2.pack(fill="x", pady=4)

        tk.Label(row2, text="Montant (FCFA):", font=FONT_BODY, bg=BG_CARD, fg=TEXT_MUTED).pack(side="left")
        self.tx_amount = tk.Entry(row2, font=FONT_BODY, bg=BG_CARD2, fg=TEXT_MAIN,
                                  insertbackground=ACCENT, relief="flat", width=14,
                                  highlightthickness=1, highlightbackground=BORDER,
                                  highlightcolor=ACCENT)
        self.tx_amount.pack(side="left", padx=8, ipady=5)

        tk.Label(row2, text="Produits achetés:", font=FONT_BODY, bg=BG_CARD, fg=TEXT_MUTED).pack(side="left", padx=(12, 0))
        self.tx_products = tk.Entry(row2, font=FONT_BODY, bg=BG_CARD2, fg=TEXT_MAIN,
                                    insertbackground=ACCENT, relief="flat", width=32,
                                    highlightthickness=1, highlightbackground=BORDER,
                                    highlightcolor=ACCENT)
        self.tx_products.pack(side="left", padx=8, ipady=5)
        tk.Label(row2, text="(ex: Riz 5kg, Huile 2L)", font=FONT_SMALL,
                 bg=BG_CARD, fg=TEXT_MUTED).pack(side="left")

        # Bouton Enregistrer
        self._btn(form_card, "✅ Enregistrer & Envoyer SMS", self.add_transaction,
                  SUCCESS, padx=24, pady=8).pack(pady=(10, 0))

        # ── Tableau transactions ──
        self._section_label(frame, "📋 Historique des Transactions")

        filter_row = tk.Frame(frame, bg=BG_DARK)
        filter_row.pack(fill="x", pady=(0, 6))
        tk.Label(filter_row, text="Filtrer par client :", font=FONT_SMALL,
                 bg=BG_DARK, fg=TEXT_MUTED).pack(side="left")
        self.filter_var = tk.StringVar(value="Tous")
        self.filter_combo = ttk.Combobox(filter_row, textvariable=self.filter_var,
                                          font=FONT_SMALL, state="readonly", width=20)
        self.filter_combo.pack(side="left", padx=8)
        self.filter_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_transactions())

        self._btn(filter_row, "🔄 Actualiser", self.refresh_transactions, ACCENT,
                  padx=10, pady=3).pack(side="right")
        self._btn(filter_row, "💬 Renvoyer SMS", self.resend_sms, ACCENT2,
                  padx=10, pady=3).pack(side="right", padx=6)

        # Table
        table_frame = tk.Frame(frame, bg=BG_CARD, highlightthickness=1,
                               highlightbackground=BORDER)
        table_frame.pack(fill="both", expand=True)

        cols = ("ID", "Date", "Client", "Type", "Montant", "Produits", "SMS")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings",
                                  selectmode="browse")
        widths = [40, 140, 130, 100, 100, 280, 60]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center" if col not in ("Produits",) else "w")

        scroll_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        self._apply_treeview_style()

    # ─── HELPERS UI ───────────────────────────────────────────────────────────
    def _section_label(self, parent, text):
        tk.Label(parent, text=text, font=FONT_HEADER, bg=parent.cget("bg"),
                 fg=TEXT_MAIN).pack(anchor="w", pady=(0, 6))

    def _btn(self, parent, text, cmd, color, padx=10, pady=5):
        btn = tk.Button(parent, text=text, font=FONT_BODY, bg=color, fg="white",
                        relief="flat", padx=padx, pady=pady, cursor="hand2",
                        activebackground=color, activeforeground="white",
                        command=cmd)
        return btn

    def _apply_treeview_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=BG_CARD, foreground=TEXT_MAIN,
                        fieldbackground=BG_CARD, rowheight=28, font=FONT_SMALL)
        style.configure("Treeview.Heading", background=BG_CARD2,
                        foreground=ACCENT, font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", ACCENT)],
                  foreground=[("selected", "white")])
        self.tree.tag_configure("credit", foreground=DANGER)
        self.tree.tag_configure("acompte", foreground=ACCENT2)
        self.tree.tag_configure("remboursement", foreground=SUCCESS)

    def update_type_buttons(self):
        pass  # Style dynamique possible

    # ─── GESTION CLIENTS ──────────────────────────────────────────────────────
    def refresh_clients(self, *args):
        q = self.search_var.get().lower()
        clients = self.db.get_clients(q)
        self.client_listbox.delete(0, "end")
        for c in clients:
            self.client_listbox.insert("end", f"  {c['name']}  •  {c['phone']}")
        self._clients_data = clients
        # Mettre à jour les combos
        names = ["Tous"] + [c["name"] for c in self.db.get_clients("")]
        self.filter_combo["values"] = names
        self.tx_client_combo["values"] = [c["name"] for c in self.db.get_clients("")]

    def on_client_select(self, event):
        sel = self.client_listbox.curselection()
        if not sel:
            return
        client = self._clients_data[sel[0]]
        balance = self.db.get_balance(client["id"])
        color = DANGER if balance > 0 else SUCCESS
        self.balance_label.config(
            text=f"{balance:,.0f} FCFA".replace(",", " "),
            fg=color
        )
        self.balance_info.config(
            text=f"Crédit impayé de {client['name']}" if balance > 0 else "✅ Aucun crédit en cours"
        )
        self.tx_client_var.set(client["name"])

    def add_client(self):
        win = ClientDialog(self, title="Nouveau Client")
        self.wait_window(win)
        if win.result:
            try:
                self.db.add_client(**win.result)
                self.refresh_clients()
                messagebox.showinfo("✅ Succès", f"Client '{win.result['name']}' ajouté.")
            except Exception as e:
                messagebox.showerror("Erreur", str(e))

    def edit_client(self):
        sel = self.client_listbox.curselection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un client.")
            return
        client = self._clients_data[sel[0]]
        win = ClientDialog(self, title="Modifier Client", data=client)
        self.wait_window(win)
        if win.result:
            self.db.update_client(client["id"], **win.result)
            self.refresh_clients()

    # ─── TRANSACTIONS ─────────────────────────────────────────────────────────
    def add_transaction(self):
        client_name = self.tx_client_var.get()
        amount_str  = self.tx_amount.get().strip()
        products    = self.tx_products.get().strip()
        tx_type     = self.tx_type_var.get()

        if not client_name:
            messagebox.showwarning("Attention", "Choisissez un client.")
            return
        if not amount_str:
            messagebox.showwarning("Attention", "Entrez un montant.")
            return
        if tx_type in ("crédit", "acompte") and not products:
            messagebox.showwarning("Attention", "Entrez les produits achetés.")
            return

        try:
            amount = float(amount_str.replace(" ", "").replace(",", "."))
        except ValueError:
            messagebox.showerror("Erreur", "Montant invalide.")
            return

        client = self.db.get_client_by_name(client_name)
        if not client:
            messagebox.showerror("Erreur", "Client introuvable.")
            return

        # Enregistrement
        tx_id = self.db.add_transaction(client["id"], tx_type, amount, products)
        balance = self.db.get_balance(client["id"])

        # Envoi SMS
        sms_sent = False
        sms_msg  = self._build_sms(client_name, tx_type, amount, products, balance)
        if self.sms.is_configured():
            ok, err = self.sms.send(client["phone"], sms_msg)
            sms_sent = ok
            if not ok:
                messagebox.showwarning("SMS", f"Transaction enregistrée mais SMS non envoyé :\n{err}")
        else:
            messagebox.showinfo("SMS", f"Transaction enregistrée.\n\n⚠ SMS non configuré. Message qui serait envoyé :\n\n{sms_msg}")

        self.db.mark_sms(tx_id, sms_sent)
        self.refresh_transactions()
        self.refresh_clients()

        # Reset formulaire
        self.tx_amount.delete(0, "end")
        self.tx_products.delete(0, "end")

        if sms_sent:
            messagebox.showinfo("✅ Succès", f"Transaction enregistrée et SMS envoyé à {client['phone']}.")

    def _build_sms(self, name, tx_type, amount, products, balance):
        now = datetime.now().strftime("%d/%m/%Y %H:%M")
        if tx_type == "crédit":
            msg = (f"Bonjour {name},\n"
                   f"✅ Achat à crédit enregistré le {now} chez Aviwalo.\n"
                   f"Produits : {products}\n"
                   f"Montant : {amount:,.0f} FCFA\n"
                   f"💳 Votre solde crédit total : {balance:,.0f} FCFA\n"
                   f"Merci de votre confiance.")
        elif tx_type == "acompte":
            msg = (f"Bonjour {name},\n"
                   f"✅ Acompte enregistré le {now}.\n"
                   f"Produits : {products}\n"
                   f"Acompte versé : {amount:,.0f} FCFA\n"
                   f"💳 Solde restant dû : {balance:,.0f} FCFA\n"
                   f"Merci de votre confiance.")
        else:  # remboursement
            msg = (f"Bonjour {name},\n"
                   f"✅ Remboursement de {amount:,.0f} FCFA reçu le {now} chez Aviwalo.\n"
                   f"💳 Solde crédit restant : {balance:,.0f} FCFA\n"
                   f"Merci !")
        return msg

    def refresh_transactions(self, *args):
        for row in self.tree.get_children():
            self.tree.delete(row)
        filter_name = self.filter_var.get()
        client_id = None
        if filter_name and filter_name != "Tous":
            c = self.db.get_client_by_name(filter_name)
            if c:
                client_id = c["id"]
        txs = self.db.get_transactions(client_id)
        for tx in txs:
            tag = tx["type"] if tx["type"] in ("crédit", "acompte", "remboursement") else ""
            sms_icon = "✅" if tx["sms_sent"] else "❌"
            sign = "+" if tx["type"] == "remboursement" else "-"
            self.tree.insert("", "end", values=(
                tx["id"],
                tx["date"],
                tx["client_name"],
                tx["type"].capitalize(),
                f"{sign}{tx['amount']:,.0f} FCFA",
                tx["products"],
                sms_icon
            ), tags=(tag,))

    def resend_sms(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez une transaction.")
            return
        vals = self.tree.item(sel[0])["values"]
        tx_id = vals[0]
        tx = self.db.get_transaction(tx_id)
        client = self.db.get_client_by_id(tx["client_id"])
        balance = self.db.get_balance(client["id"])
        msg = self._build_sms(client["name"], tx["type"], tx["amount"],
                              tx["products"], balance)
        if self.sms.is_configured():
            ok, err = self.sms.send(client["phone"], msg)
            if ok:
                self.db.mark_sms(tx_id, True)
                self.refresh_transactions()
                messagebox.showinfo("✅", "SMS renvoyé avec succès.")
            else:
                messagebox.showerror("Erreur SMS", err)
        else:
            messagebox.showinfo("SMS (aperçu)", msg)

    # ─── CONFIG SMS ───────────────────────────────────────────────────────────
    def open_sms_config(self):
        win = SMSConfigDialog(self, self.sms)
        self.wait_window(win)


# ─── Dialogue Ajout / Modification Client ────────────────────────────────────
class ClientDialog(tk.Toplevel):
    def __init__(self, parent, title="Client", data=None):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=BG_DARK)
        self.resizable(False, False)
        self.result = None
        self.grab_set()

        fields = [("Nom complet *", "name"), ("Téléphone * (+XXX...)", "phone"),
                  ("Adresse", "address"), ("Note", "note")]
        self.vars = {}
        tk.Label(self, text=title, font=FONT_HEADER, bg=BG_DARK, fg=ACCENT).grid(
            row=0, column=0, columnspan=2, pady=(16, 10), padx=24)

        for i, (label, key) in enumerate(fields, 1):
            tk.Label(self, text=label, font=FONT_BODY, bg=BG_DARK, fg=TEXT_MUTED).grid(
                row=i, column=0, sticky="e", padx=(24, 8), pady=4)
            var = tk.StringVar(value=data.get(key, "") if data else "")
            self.vars[key] = var
            tk.Entry(self, textvariable=var, font=FONT_BODY, bg=BG_CARD2, fg=TEXT_MAIN,
                     insertbackground=ACCENT, relief="flat", width=28,
                     highlightthickness=1, highlightbackground=BORDER,
                     highlightcolor=ACCENT).grid(row=i, column=1, padx=(0, 24), pady=4, ipady=5)

        btn_row = tk.Frame(self, bg=BG_DARK)
        btn_row.grid(row=len(fields)+1, column=0, columnspan=2, pady=14)
        tk.Button(btn_row, text="✅ Enregistrer", font=FONT_BODY, bg=SUCCESS, fg="white",
                  relief="flat", padx=16, pady=6, cursor="hand2",
                  command=self._save).pack(side="left", padx=6)
        tk.Button(btn_row, text="Annuler", font=FONT_BODY, bg=BG_CARD2, fg=TEXT_MUTED,
                  relief="flat", padx=16, pady=6, cursor="hand2",
                  command=self.destroy).pack(side="left", padx=6)

    def _save(self):
        name  = self.vars["name"].get().strip()
        phone = self.vars["phone"].get().strip()
        if not name or not phone:
            messagebox.showwarning("Attention", "Nom et téléphone obligatoires.", parent=self)
            return
        self.result = {k: v.get().strip() for k, v in self.vars.items()}
        self.destroy()


# ─── Dialogue Config SMS ─────────────────────────────────────────────────────
class SMSConfigDialog(tk.Toplevel):
    def __init__(self, parent, sms_service):
        super().__init__(parent)
        self.title("⚙ Configuration SMS (TextBee)")
        self.configure(bg=BG_DARK)
        self.resizable(False, False)
        self.sms = sms_service
        self.grab_set()

        cfg = sms_service.config

        # ── En-tête ──
        tk.Label(self, text="📱 Configuration TextBee SMS", font=FONT_HEADER,
                 bg=BG_DARK, fg=ACCENT).grid(row=0, column=0, columnspan=2,
                                              pady=(16, 4), padx=24)
        tk.Label(self,
                 text="TextBee transforme votre téléphone Android en passerelle SMS gratuite.",
                 font=FONT_SMALL, bg=BG_DARK, fg=TEXT_MUTED).grid(
                     row=1, column=0, columnspan=2, pady=(0, 10))

        # ── Champs ──
        fields = [
            ("API Key TextBee", "api_key", True),
            ("Device ID", "device_id", False),
        ]
        self.vars = {}
        for i, (label, key, hidden) in enumerate(fields, 2):
            tk.Label(self, text=label, font=FONT_BODY, bg=BG_DARK,
                     fg=TEXT_MUTED).grid(row=i, column=0, sticky="e",
                                         padx=(24, 8), pady=8)
            var = tk.StringVar(value=cfg.get(key, ""))
            self.vars[key] = var
            show = "*" if hidden else ""
            tk.Entry(self, textvariable=var, font=FONT_MONO, bg=BG_CARD2,
                     fg=TEXT_MAIN, insertbackground=ACCENT, relief="flat",
                     width=38, show=show,
                     highlightthickness=1, highlightbackground=BORDER,
                     highlightcolor=ACCENT).grid(row=i, column=1,
                                                  padx=(0, 24), pady=8, ipady=5)

        # ── Guide rapide ──
        guide = (
            "📋 Comment obtenir vos identifiants TextBee :\n"
            "  1. Inscrivez-vous gratuitement sur textbee.dev\n"
            "  2. Installez l'app TextBee sur votre Android\n"
            "  3. Copiez votre API Key depuis le tableau de bord\n"
            "  4. Copiez votre Device ID depuis l'app Android"
        )
        tk.Label(self, text=guide, font=FONT_SMALL, bg=BG_CARD2, fg=TEXT_MUTED,
                 justify="left", padx=14, pady=10,
                 relief="flat").grid(row=4, column=0, columnspan=2,
                                     padx=24, pady=(4, 10), sticky="ew")

        # ── Boutons ──
        btn_row = tk.Frame(self, bg=BG_DARK)
        btn_row.grid(row=5, column=0, columnspan=2, pady=12)
        tk.Button(btn_row, text="💾 Sauvegarder", font=FONT_BODY, bg=SUCCESS,
                  fg="white", relief="flat", padx=16, pady=6, cursor="hand2",
                  command=self._save).pack(side="left", padx=6)
        tk.Button(btn_row, text="🧪 Tester", font=FONT_BODY, bg=ACCENT,
                  fg="white", relief="flat", padx=16, pady=6, cursor="hand2",
                  command=self._test).pack(side="left", padx=6)
        tk.Button(btn_row, text="🌐 textbee.dev", font=FONT_BODY, bg=BG_CARD2,
                  fg=TEXT_MUTED, relief="flat", padx=16, pady=6, cursor="hand2",
                  command=lambda: __import__("webbrowser").open("https://textbee.dev")
                  ).pack(side="left", padx=6)
        tk.Button(btn_row, text="Fermer", font=FONT_BODY, bg=BG_CARD2,
                  fg=TEXT_MUTED, relief="flat", padx=16, pady=6, cursor="hand2",
                  command=self.destroy).pack(side="left", padx=6)

    def _save(self):
        cfg = {k: v.get().strip() for k, v in self.vars.items()}
        self.sms.save_config(cfg)
        messagebox.showinfo("✅", "Configuration sauvegardée.", parent=self)

    def _test(self):
        self._save()
        num = simpledialog.askstring("Test SMS", "Entrez un numéro de test (+XXX...):",
                                      parent=self)
        if num:
            ok, err = self.sms.send(num, "✅ Test GestCredit Pro — SMS fonctionnel !")
            if ok:
                messagebox.showinfo("✅ Succès", f"SMS de test envoyé à {num}.", parent=self)
            else:
                messagebox.showerror("Erreur", f"Échec : {err}", parent=self)


if __name__ == "__main__":
    app = CreditManagerApp()
    app.mainloop()
