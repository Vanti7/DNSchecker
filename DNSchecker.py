import csv
import queue
import threading
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, scrolledtext, ttk
from typing import Dict, List

import dns.resolver


class DNSPropagationGUI:
    """Interface graphique pour vérifier la propagation DNS"""

    DNS_SERVERS = [
        ("8.8.8.8", "Google"),
        ("8.8.4.4", "Google Secondary"),
        ("1.1.1.1", "Cloudflare"),
        ("1.0.0.1", "Cloudflare Secondary"),
        ("208.67.222.222", "OpenDNS"),
        ("208.67.220.220", "OpenDNS Secondary"),
        ("91.151.64.234", "ns1.cetsi.fr"),
        ("91.151.65.234", "ns2.cetsi.eu"),
    ]

    def __init__(self, root):
        self.root = root
        self.root.title("Analyseur de Propagation DNS")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)

        self.csv_file = None
        self.csv_data = []
        self.column_mapping = {}
        self.queue = queue.Queue()
        self.is_checking = False

        self.setup_ui()
        self.check_queue()

    def setup_ui(self):
        """Configure l'interface utilisateur"""
        # Style
        style = ttk.Style()
        style.theme_use("clam")

        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        # Section 1: Chargement du fichier
        file_frame = ttk.LabelFrame(main_frame, text="📁 Fichier CSV", padding="10")
        file_frame.grid(
            row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        self.file_label = ttk.Label(
            file_frame, text="Aucun fichier chargé", foreground="gray"
        )
        self.file_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 10))

        ttk.Button(file_frame, text="Charger CSV", command=self.load_csv).grid(
            row=0, column=1
        )

        file_frame.columnconfigure(0, weight=1)

        # Section 2: Mapping des colonnes
        self.mapping_frame = ttk.LabelFrame(
            main_frame, text="🔗 Mapping des colonnes", padding="10"
        )
        self.mapping_frame.grid(
            row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )
        self.mapping_frame.grid_remove()  # Caché par défaut

        ttk.Label(self.mapping_frame, text="Colonne Domain:").grid(
            row=0, column=0, sticky=tk.W, pady=5
        )
        self.domain_combo = ttk.Combobox(self.mapping_frame, state="readonly", width=30)
        self.domain_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 20))

        ttk.Label(self.mapping_frame, text="Colonne Type:").grid(
            row=0, column=2, sticky=tk.W, pady=5
        )
        self.type_combo = ttk.Combobox(self.mapping_frame, state="readonly", width=30)
        self.type_combo.grid(row=0, column=3, sticky=(tk.W, tk.E), padx=(10, 0))

        ttk.Label(self.mapping_frame, text="Colonne Valeur (optionnel):").grid(
            row=1, column=0, sticky=tk.W, pady=5
        )
        self.value_combo = ttk.Combobox(self.mapping_frame, state="readonly", width=30)
        self.value_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 20))

        ttk.Button(
            self.mapping_frame, text="Prévisualiser", command=self.preview_data
        ).grid(row=1, column=2, columnspan=2, sticky=tk.E, pady=(5, 0))

        self.mapping_frame.columnconfigure(1, weight=1)
        self.mapping_frame.columnconfigure(3, weight=1)

        # Section 3: Prévisualisation
        self.preview_frame = ttk.LabelFrame(
            main_frame, text="👁️ Prévisualisation des données", padding="10"
        )
        self.preview_frame.grid(
            row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10)
        )
        self.preview_frame.grid_remove()

        # Treeview pour la prévisualisation
        preview_scroll = ttk.Scrollbar(self.preview_frame)
        preview_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.preview_tree = ttk.Treeview(
            self.preview_frame,
            columns=("domain", "type", "value"),
            show="headings",
            height=6,
            yscrollcommand=preview_scroll.set,
        )
        preview_scroll.config(command=self.preview_tree.yview)

        self.preview_tree.heading("domain", text="Domain")
        self.preview_tree.heading("type", text="Type")
        self.preview_tree.heading("value", text="Valeur Attendue")

        self.preview_tree.column("domain", width=300)
        self.preview_tree.column("type", width=100)
        self.preview_tree.column("value", width=300)

        self.preview_tree.pack(fill=tk.BOTH, expand=True)

        # Menu contextuel pour copier
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(
            label="📋 Copier Domain", command=lambda: self.copy_cell_value(0)
        )
        self.context_menu.add_command(
            label="📋 Copier Type", command=lambda: self.copy_cell_value(1)
        )
        self.context_menu.add_command(
            label="📋 Copier Valeur", command=lambda: self.copy_cell_value(2)
        )
        self.context_menu.add_separator()
        self.context_menu.add_command(
            label="📄 Copier la ligne entière", command=self.copy_selected_row
        )
        self.context_menu.add_command(
            label="📊 Copier tout", command=self.copy_all_preview
        )

        # Bind du clic droit
        self.preview_tree.bind("<Button-3>", self.show_context_menu)

        # Section 4: Bouton de vérification
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=(0, 10))

        self.check_button = ttk.Button(
            button_frame,
            text="🚀 Vérifier la Propagation",
            command=self.start_check,
            state="disabled",
        )
        self.check_button.pack(side=tk.LEFT, padx=5)

        self.stop_button = ttk.Button(
            button_frame, text="⏹️ Arrêter", command=self.stop_check, state="disabled"
        )
        self.stop_button.pack(side=tk.LEFT, padx=5)

        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode="indeterminate")
        self.progress.grid(
            row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        # Section 5: Résultats
        results_frame = ttk.LabelFrame(main_frame, text="📊 Résultats", padding="10")
        results_frame.grid(
            row=5, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S)
        )

        self.results_text = scrolledtext.ScrolledText(
            results_frame, height=20, wrap=tk.WORD
        )
        self.results_text.pack(fill=tk.BOTH, expand=True)

        # Configuration des tags pour la coloration
        self.results_text.tag_config("success", foreground="green")
        self.results_text.tag_config("warning", foreground="orange")
        self.results_text.tag_config("error", foreground="red")
        self.results_text.tag_config("info", foreground="blue")
        self.results_text.tag_config("bold", font=("TkDefaultFont", 10, "bold"))

        # Configuration du redimensionnement
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(5, weight=1)

    def load_csv(self):
        """Charge un fichier CSV"""
        filename = filedialog.askopenfilename(
            title="Sélectionner un fichier CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )

        if not filename:
            return

        try:
            with open(filename, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                self.csv_data = list(reader)

            if not self.csv_data:
                messagebox.showerror("Erreur", "Le fichier CSV est vide")
                return

            self.csv_file = filename
            self.file_label.config(
                text=f"✅ {filename.split('/')[-1]} ({len(self.csv_data)} lignes)",
                foreground="green",
            )

            # Remplir les combobox avec les colonnes
            columns = list(self.csv_data[0].keys())

            self.domain_combo["values"] = columns
            self.type_combo["values"] = columns
            self.value_combo["values"] = [""] + columns

            # Auto-détection intelligente
            for col in columns:
                col_lower = col.lower().strip()
                if (
                    "domain" in col_lower
                    or "nom" in col_lower
                    or "name" in col_lower
                    or "host" in col_lower
                ):
                    self.domain_combo.set(col)
                elif "type" in col_lower:
                    self.type_combo.set(col)
                elif (
                    "value" in col_lower
                    or "valeur" in col_lower
                    or "cible" in col_lower
                    or "target" in col_lower
                    or "data" in col_lower
                ):
                    self.value_combo.set(col)

            self.mapping_frame.grid()
            self.log("✅ Fichier chargé avec succès!", "success")
            self.log(f"📋 Colonnes disponibles: {', '.join(columns)}", "info")

        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de charger le fichier:\n{e}")

    def preview_data(self):
        """Prévisualise les données mappées"""
        domain_col = self.domain_combo.get()
        type_col = self.type_combo.get()
        value_col = self.value_combo.get()

        if not domain_col or not type_col:
            messagebox.showwarning(
                "Attention",
                "Veuillez sélectionner au moins les colonnes Domain et Type",
            )
            return

        # Effacer la prévisualisation
        for item in self.preview_tree.get_children():
            self.preview_tree.delete(item)

        # Remplir avec les données
        count = 0
        for row in self.csv_data[:50]:  # Limiter à 50 lignes
            domain = row.get(domain_col, "").strip()
            rec_type = row.get(type_col, "").strip()
            value = row.get(value_col, "").strip() if value_col else ""

            if domain and rec_type:
                self.preview_tree.insert("", tk.END, values=(domain, rec_type, value))
                count += 1

        self.preview_frame.grid()
        self.check_button.config(state="normal")
        self.log(f"👁️ Prévisualisation: {count} enregistrements valides trouvés", "info")

    def start_check(self):
        """Démarre la vérification DNS"""
        if self.is_checking:
            return

        domain_col = self.domain_combo.get()
        type_col = self.type_combo.get()
        value_col = self.value_combo.get()

        if not domain_col or not type_col:
            messagebox.showwarning(
                "Attention", "Veuillez mapper les colonnes et prévisualiser"
            )
            return

        self.is_checking = True
        self.check_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.progress.start()

        self.results_text.delete(1.0, tk.END)
        self.log("🚀 Démarrage de la vérification DNS...\n", "bold")

        # Lancer dans un thread séparé
        thread = threading.Thread(
            target=self.check_dns_threaded, args=(domain_col, type_col, value_col)
        )
        thread.daemon = True
        thread.start()

    def stop_check(self):
        """Arrête la vérification"""
        self.is_checking = False
        self.stop_button.config(state="disabled")
        self.log("\n⏹️ Vérification arrêtée par l'utilisateur", "warning")

    def check_dns_threaded(self, domain_col, type_col, value_col):
        """Vérifie le DNS dans un thread séparé"""
        total = len(self.csv_data)
        propagated_full = 0

        for idx, row in enumerate(self.csv_data):
            if not self.is_checking:
                break

            domain = row.get(domain_col, "").strip()
            rec_type = row.get(type_col, "").strip().upper()
            expected = row.get(value_col, "").strip() if value_col else None

            if not domain or not rec_type:
                continue

            self.queue.put(("log", f"\n{'='*60}\n", "bold"))
            self.queue.put(
                (
                    "log",
                    f"🔍 [{idx+1}/{total}] Vérification: {domain} ({rec_type})\n",
                    "info",
                )
            )

            propagated_count = 0

            for dns_ip, dns_name in self.DNS_SERVERS:
                if not self.is_checking:
                    break

                values = self.query_dns(domain, rec_type, dns_ip)

                if expected:
                    if any(expected.lower() in v.lower() for v in values):
                        propagated_count += 1
                        self.queue.put(
                            (
                                "log",
                                f"  ✅ {dns_name}: {', '.join(values)}\n",
                                "success",
                            )
                        )
                    else:
                        self.queue.put(
                            (
                                "log",
                                f"  ⏳ {dns_name}: {', '.join(values)}\n",
                                "warning",
                            )
                        )
                else:
                    self.queue.put(
                        ("log", f"  ℹ️  {dns_name}: {', '.join(values)}\n", "info")
                    )

            if expected:
                percent = (propagated_count / len(self.DNS_SERVERS)) * 100
                if percent == 100:
                    propagated_full += 1
                    self.queue.put(
                        (
                            "log",
                            f"\n📊 Propagation: {percent:.0f}% ✅ COMPLET\n",
                            "success",
                        )
                    )
                else:
                    self.queue.put(
                        (
                            "log",
                            f"\n📊 Propagation: {percent:.0f}% ⏳ EN COURS\n",
                            "warning",
                        )
                    )

        # Résumé final
        if self.is_checking:
            self.queue.put(("log", f"\n{'='*60}\n", "bold"))
            self.queue.put(("log", "📈 RÉSUMÉ FINAL\n", "bold"))
            self.queue.put(("log", f"{'='*60}\n", "bold"))
            self.queue.put(("log", f"Total vérifié: {total}\n", "info"))
            if value_col:
                self.queue.put(
                    (
                        "log",
                        f"Propagation complète (100%): {propagated_full}/{total}\n",
                        "success" if propagated_full == total else "warning",
                    )
                )

        self.queue.put(("done", None, None))

    def query_dns(self, domain, record_type, dns_server):
        """Interroge un serveur DNS"""
        resolver = dns.resolver.Resolver()
        resolver.nameservers = [dns_server]
        resolver.timeout = 3
        resolver.lifetime = 3

        try:
            answers = resolver.resolve(domain, record_type)
            return [str(rdata) for rdata in answers]
        except dns.resolver.NXDOMAIN:
            return ["NXDOMAIN"]
        except dns.resolver.NoAnswer:
            return ["NO_ANSWER"]
        except dns.resolver.Timeout:
            return ["TIMEOUT"]
        except Exception as e:
            return [f"ERROR: {str(e)[:50]}"]

    def check_queue(self):
        """Vérifie la queue pour les mises à jour UI"""
        try:
            while True:
                msg_type, text, tag = self.queue.get_nowait()

                if msg_type == "log":
                    self.log(text, tag)
                elif msg_type == "done":
                    self.progress.stop()
                    self.check_button.config(state="normal")
                    self.stop_button.config(state="disabled")
                    self.is_checking = False

        except queue.Empty:
            pass

        self.root.after(100, self.check_queue)

    def log(self, text, tag=None):
        """Ajoute du texte aux résultats"""
        self.results_text.insert(tk.END, text, tag)
        self.results_text.see(tk.END)
        self.results_text.update()

    def show_context_menu(self, event):
        """Affiche le menu contextuel"""
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

    def copy_cell_value(self, column_index):
        """Copie la valeur d'une cellule spécifique"""
        selection = self.preview_tree.selection()
        if not selection:
            messagebox.showwarning("Attention", "Veuillez sélectionner une ligne")
            return

        item = self.preview_tree.item(selection[0])
        values = item["values"]

        if column_index >= len(values):
            messagebox.showwarning("Attention", "Colonne non disponible")
            return

        cell_value = str(values[column_index])
        column_names = ["Domain", "Type", "Valeur"]

        self.root.clipboard_clear()
        self.root.clipboard_append(cell_value)
        self.log(f"📋 {column_names[column_index]} copié: {cell_value}\n", "info")

    def copy_selected_row(self):
        """Copie la ligne sélectionnée dans le presse-papiers"""
        selection = self.preview_tree.selection()
        if not selection:
            messagebox.showwarning(
                "Attention", "Veuillez sélectionner une ligne à copier"
            )
            return

        item = self.preview_tree.item(selection[0])
        values = item["values"]

        # Format: Domain | Type | Valeur
        text_to_copy = f"{values[0]}\t{values[1]}\t{values[2]}"

        self.root.clipboard_clear()
        self.root.clipboard_append(text_to_copy)
        self.log(f"📋 Ligne entière copiée: {values[0]} ({values[1]})\n", "info")

    def copy_all_preview(self):
        """Copie toutes les données de prévisualisation"""
        items = self.preview_tree.get_children()
        if not items:
            messagebox.showwarning("Attention", "Aucune donnée à copier")
            return

        lines = []
        # En-tête
        lines.append("Domain\tType\tValeur Attendue")

        # Données
        for item in items:
            values = self.preview_tree.item(item)["values"]
            lines.append(f"{values[0]}\t{values[1]}\t{values[2]}")

        text_to_copy = "\n".join(lines)

        self.root.clipboard_clear()
        self.root.clipboard_append(text_to_copy)
        self.log(f"📋 {len(items)} lignes copiées dans le presse-papiers\n", "info")


if __name__ == "__main__":
    root = tk.Tk()
    app = DNSPropagationGUI(root)
    root.mainloop()
