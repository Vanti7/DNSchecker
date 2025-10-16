"""
Module de l'interface graphique
"""

import tkinter as tk

try:
    from tkinter import filedialog, messagebox, scrolledtext, ttk
except ImportError:
    # Fallback pour certaines installations
    import tkinter.ttk as ttk
    from tkinter import filedialog, messagebox, scrolledtext

import queue
from typing import Any, Dict, List, Optional

try:
    from .config import MESSAGES, TEXT_TAGS, UI_CONFIG
    from .csv_handler import CSVHandler
    from .dns_checker import DNSChecker
    from .dns_filter import DNSFilter
except ImportError:
    from config import MESSAGES, TEXT_TAGS, UI_CONFIG
    from csv_handler import CSVHandler
    from dns_checker import DNSChecker
    from dns_filter import DNSFilter


class DNSPropagationGUI:
    """Interface graphique pour vérifier la propagation DNS"""

    def __init__(self, root):
        self.root = root
        self.root.title(UI_CONFIG["window_title"])
        self.root.geometry(UI_CONFIG["window_size"])
        self.root.resizable(True, True)

        # Composants
        self.csv_handler = CSVHandler()
        self.dns_checker = DNSChecker()
        self.dns_filter = DNSFilter()

        # Variables d'état
        self.column_mapping = {}
        self.ui_queue = queue.Queue()
        self.is_checking = False
        self.all_results = []  # Stocke tous les résultats avant filtrage
        self.manual_records = []  # Enregistrements saisis manuellement

        self.setup_ui()
        self.check_queue()

    def setup_ui(self):
        """Configure l'interface utilisateur"""
        # Style
        style = ttk.Style()
        style.theme_use(UI_CONFIG["theme"])

        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        self._setup_file_section(main_frame)
        self._setup_manual_entry_section(main_frame)
        self._setup_mapping_section(main_frame)
        self._setup_preview_section(main_frame)
        self._setup_dns_servers_section(main_frame)
        self._setup_filter_section(main_frame)
        self._setup_control_section(main_frame)
        self._setup_results_section(main_frame)

        # Configuration du redimensionnement
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(8, weight=1)

    def _setup_file_section(self, parent):
        """Configure la section de chargement de fichier"""
        file_frame = ttk.LabelFrame(parent, text="📁 Fichier CSV", padding="10")
        file_frame.grid(
            row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        self.file_label = ttk.Label(
            file_frame, text=MESSAGES["no_file_loaded"], foreground="gray"
        )
        self.file_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 10))

        ttk.Button(file_frame, text="Charger CSV", command=self.load_csv).grid(
            row=0, column=1
        )

        file_frame.columnconfigure(0, weight=1)

    def _setup_manual_entry_section(self, parent):
        """Configure la section de saisie manuelle"""
        manual_frame = ttk.LabelFrame(
            parent, text="✍️ Saisie manuelle", padding="10"
        )
        manual_frame.grid(
            row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        # Frame pour l'ajout d'enregistrements
        add_frame = ttk.Frame(manual_frame)
        add_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Label(add_frame, text="Domaine:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.manual_domain_entry = ttk.Entry(add_frame, width=30)
        self.manual_domain_entry.grid(row=0, column=1, padx=5)
        self.manual_domain_entry.bind("<Return>", lambda e: self.add_manual_record())

        ttk.Label(add_frame, text="Type:").grid(row=0, column=2, sticky=tk.W, padx=(10, 5))
        self.manual_type_combo = ttk.Combobox(
            add_frame,
            values=["A", "AAAA", "CNAME", "MX", "TXT", "NS", "SOA", "PTR"],
            width=10,
            state="readonly",
        )
        self.manual_type_combo.set("A")
        self.manual_type_combo.grid(row=0, column=3, padx=5)

        ttk.Label(add_frame, text="Valeur attendue (optionnel):").grid(
            row=0, column=4, sticky=tk.W, padx=(10, 5)
        )
        self.manual_value_entry = ttk.Entry(add_frame, width=30)
        self.manual_value_entry.grid(row=0, column=5, padx=5)
        self.manual_value_entry.bind("<Return>", lambda e: self.add_manual_record())

        ttk.Button(
            add_frame, text="➕ Ajouter", command=self.add_manual_record
        ).grid(row=0, column=6, padx=5)

        # Liste des enregistrements manuels
        list_frame = ttk.Frame(manual_frame)
        list_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Scrollbar
        manual_scroll = ttk.Scrollbar(list_frame)
        manual_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Treeview pour afficher les enregistrements manuels
        self.manual_tree = ttk.Treeview(
            list_frame,
            columns=("domain", "type", "value"),
            show="headings",
            height=5,
            yscrollcommand=manual_scroll.set,
        )
        manual_scroll.config(command=self.manual_tree.yview)

        self.manual_tree.heading("domain", text="Domaine")
        self.manual_tree.heading("type", text="Type")
        self.manual_tree.heading("value", text="Valeur Attendue")

        self.manual_tree.column("domain", width=250)
        self.manual_tree.column("type", width=80)
        self.manual_tree.column("value", width=250)

        self.manual_tree.pack(fill=tk.BOTH, expand=True)

        # Boutons d'action
        button_frame = ttk.Frame(manual_frame)
        button_frame.grid(row=2, column=0, sticky=tk.W, pady=(5, 0))

        ttk.Button(
            button_frame, text="🗑️ Supprimer sélection", command=self.remove_manual_record
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_frame, text="🧹 Tout effacer", command=self.clear_manual_records
        ).pack(side=tk.LEFT, padx=5)

        self.manual_count_label = ttk.Label(
            button_frame, text="0 enregistrement(s)", foreground="blue"
        )
        self.manual_count_label.pack(side=tk.LEFT, padx=20)

        manual_frame.columnconfigure(0, weight=1)

        # Bind pour supprimer avec la touche Delete
        self.manual_tree.bind("<Delete>", lambda e: self.remove_manual_record())

    def _setup_mapping_section(self, parent):
        """Configure la section de mapping des colonnes"""
        self.mapping_frame = ttk.LabelFrame(
            parent, text="🔗 Mapping des colonnes", padding="10"
        )
        self.mapping_frame.grid(
            row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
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

        # Checkbox pour activer/désactiver la vérification de propagation
        self.check_propagation_var = tk.BooleanVar(value=False)
        self.check_propagation_cb = ttk.Checkbutton(
            self.mapping_frame,
            text="Vérifier la propagation (nécessite la colonne Valeur)",
            variable=self.check_propagation_var,
            command=self.toggle_propagation_check
        )
        self.check_propagation_cb.grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=(5, 0))

        ttk.Button(
            self.mapping_frame, text="Prévisualiser", command=self.preview_data
        ).grid(row=3, column=2, columnspan=2, sticky=tk.E, pady=(5, 0))

        self.mapping_frame.columnconfigure(1, weight=1)
        self.mapping_frame.columnconfigure(3, weight=1)

    def _setup_preview_section(self, parent):
        """Configure la section de prévisualisation"""
        self.preview_frame = ttk.LabelFrame(
            parent, text="👁️ Prévisualisation des données", padding="10"
        )
        self.preview_frame.grid(
            row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10)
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

        self._setup_context_menu()

    def _setup_context_menu(self):
        """Configure le menu contextuel"""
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

    def _setup_dns_servers_section(self, parent):
        """Configure la section de sélection des serveurs DNS"""
        dns_frame = ttk.LabelFrame(
            parent, text="🌐 Serveurs DNS", padding="10"
        )
        dns_frame.grid(
            row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        # Frame pour les checkboxes des serveurs
        servers_frame = ttk.Frame(dns_frame)
        servers_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(servers_frame, text="Serveurs à interroger:").pack(
            side=tk.LEFT, padx=(0, 10)
        )

        # Importer la configuration des serveurs DNS
        try:
            from .config import DNS_SERVERS
        except ImportError:
            from config import DNS_SERVERS

        # Créer les checkboxes pour chaque serveur DNS
        self.dns_server_vars = {}
        for dns_ip, dns_name in DNS_SERVERS:
            var = tk.BooleanVar(value=True)  # Tous sélectionnés par défaut
            self.dns_server_vars[dns_ip] = {"name": dns_name, "var": var}
            
            cb = ttk.Checkbutton(
                servers_frame,
                text=dns_name,
                variable=var,
                command=self.update_dns_server_count
            )
            cb.pack(side=tk.LEFT, padx=5)

        # Boutons pour sélectionner/désélectionner tout
        button_frame = ttk.Frame(dns_frame)
        button_frame.grid(row=1, column=0, sticky=tk.W, pady=(5, 0))

        ttk.Button(
            button_frame, text="✅ Tout sélectionner", command=self.select_all_dns_servers
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_frame, text="❌ Tout désélectionner", command=self.deselect_all_dns_servers
        ).pack(side=tk.LEFT, padx=5)

        self.dns_server_count_label = ttk.Label(
            button_frame, text=f"{len(DNS_SERVERS)} serveur(s) sélectionné(s)", foreground="blue"
        )
        self.dns_server_count_label.pack(side=tk.LEFT, padx=20)

        dns_frame.columnconfigure(0, weight=1)

    def _setup_filter_section(self, parent):
        """Configure la section de filtrage"""
        self.filter_frame = ttk.LabelFrame(
            parent, text="🔍 Filtres DNS", padding="10"
        )
        self.filter_frame.grid(
            row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )
        self.filter_frame.grid_remove()  # Caché par défaut

        # Frame pour les filtres par type
        type_filter_frame = ttk.Frame(self.filter_frame)
        type_filter_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(type_filter_frame, text="Types d'enregistrements:").pack(
            side=tk.LEFT, padx=(0, 10)
        )

        # Checkboxes pour les types d'enregistrements
        self.filter_types = {}
        record_types = ["A", "AAAA", "CNAME", "MX", "TXT", "NS", "SOA", "PTR"]

        for record_type in record_types:
            var = tk.BooleanVar(value=True)
            self.filter_types[record_type] = var
            cb = ttk.Checkbutton(
                type_filter_frame,
                text=record_type,
                variable=var,
                command=self.apply_filters_to_results,
            )
            cb.pack(side=tk.LEFT, padx=5)

        # Frame pour les filtres prédéfinis
        preset_filter_frame = ttk.Frame(self.filter_frame)
        preset_filter_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(preset_filter_frame, text="Filtres prédéfinis:").pack(
            side=tk.LEFT, padx=(0, 10)
        )

        self.preset_filter_var = tk.StringVar(value="none")
        presets = [
            ("Aucun", "none"),
            ("SPF uniquement", "spf"),
            ("DMARC uniquement", "dmarc"),
            ("DKIM uniquement", "dkim"),
        ]

        for text, value in presets:
            rb = ttk.Radiobutton(
                preset_filter_frame,
                text=text,
                variable=self.preset_filter_var,
                value=value,
                command=self.apply_filters_to_results,
            )
            rb.pack(side=tk.LEFT, padx=5)

        # Frame pour le filtre de contenu personnalisé
        content_filter_frame = ttk.Frame(self.filter_frame)
        content_filter_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(content_filter_frame, text="Recherche dans le contenu:").pack(
            side=tk.LEFT, padx=(0, 10)
        )

        self.content_filter_entry = ttk.Entry(content_filter_frame, width=30)
        self.content_filter_entry.pack(side=tk.LEFT, padx=5)
        self.content_filter_entry.bind("<KeyRelease>", lambda e: self.apply_filters_to_results())

        ttk.Button(
            content_filter_frame,
            text="Effacer filtres",
            command=self.clear_filters,
        ).pack(side=tk.LEFT, padx=5)

        # Label pour afficher le nombre de résultats filtrés
        self.filter_status_label = ttk.Label(
            self.filter_frame, text="", foreground="blue"
        )
        self.filter_status_label.grid(row=3, column=0, sticky=tk.W, pady=(5, 0))

    def _setup_control_section(self, parent):
        """Configure la section des contrôles"""
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=6, column=0, columnspan=2, pady=(0, 10))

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
        self.progress = ttk.Progressbar(parent, mode="indeterminate")
        self.progress.grid(
            row=7, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

    def _setup_results_section(self, parent):
        """Configure la section des résultats"""
        results_frame = ttk.LabelFrame(parent, text="📊 Résultats", padding="10")
        results_frame.grid(
            row=8, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S)
        )

        self.results_text = scrolledtext.ScrolledText(
            results_frame, height=20, wrap=tk.WORD
        )
        self.results_text.pack(fill=tk.BOTH, expand=True)

        # Configuration des tags pour la coloration
        for tag_name, tag_config in TEXT_TAGS.items():
            self.results_text.tag_config(tag_name, **tag_config)

    def load_csv(self):
        """Charge un fichier CSV"""
        filename = filedialog.askopenfilename(
            title="Sélectionner un fichier CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )

        if not filename:
            return

        if not self.csv_handler.load_file(filename):
            messagebox.showerror("Erreur", "Impossible de charger le fichier CSV")
            return

        # Mise à jour de l'interface
        self.file_label.config(
            text=MESSAGES["file_loaded"].format(
                filename=filename.split("/")[-1].split("\\")[-1],
                count=self.csv_handler.get_row_count(),
            ),
            foreground="green",
        )

        # Remplir les combobox avec les colonnes
        columns = self.csv_handler.get_columns()
        self.domain_combo["values"] = columns
        self.type_combo["values"] = columns
        self.value_combo["values"] = [""] + columns

        # Auto-détection des colonnes
        detected = self.csv_handler.auto_detect_columns()
        if detected["domain"]:
            self.domain_combo.set(detected["domain"])
        if detected["type"]:
            self.type_combo.set(detected["type"])
        if detected["value"]:
            self.value_combo.set(detected["value"])

        self.mapping_frame.grid()
        self.log(MESSAGES["file_loaded_success"], "success")
        self.log(
            MESSAGES["columns_available"].format(columns=", ".join(columns)), "info"
        )

    def toggle_propagation_check(self):
        """Active/désactive la vérification de propagation"""
        if self.check_propagation_var.get():
            # Activer la vérification de propagation
            self.value_combo.config(state="readonly")
            self.log("✅ Vérification de propagation activée\n", "info")
        else:
            # Désactiver la vérification de propagation
            self.value_combo.set("")
            self.log("ℹ️ Vérification de propagation désactivée (consultation simple)\n", "info")

    def select_all_dns_servers(self):
        """Sélectionne tous les serveurs DNS"""
        for server_data in self.dns_server_vars.values():
            server_data["var"].set(True)
        self.update_dns_server_count()

    def deselect_all_dns_servers(self):
        """Désélectionne tous les serveurs DNS"""
        for server_data in self.dns_server_vars.values():
            server_data["var"].set(False)
        self.update_dns_server_count()

    def update_dns_server_count(self):
        """Met à jour le compteur de serveurs DNS sélectionnés"""
        count = sum(1 for server_data in self.dns_server_vars.values() if server_data["var"].get())
        total = len(self.dns_server_vars)
        self.dns_server_count_label.config(text=f"{count}/{total} serveur(s) sélectionné(s)")

    def get_selected_dns_servers(self):
        """Retourne la liste des serveurs DNS sélectionnés"""
        selected = []
        for dns_ip, server_data in self.dns_server_vars.items():
            if server_data["var"].get():
                selected.append((dns_ip, server_data["name"]))
        return selected

    def preview_data(self):
        """Prévisualise les données mappées"""
        domain_col = self.domain_combo.get()
        type_col = self.type_combo.get()
        value_col = self.value_combo.get() if self.check_propagation_var.get() else None

        # Validation - la colonne valeur n'est requise que si on vérifie la propagation
        if not domain_col or not type_col:
            messagebox.showwarning("Attention", "Les colonnes Domain et Type sont requises")
            return

        if self.check_propagation_var.get() and not value_col:
            messagebox.showwarning(
                "Attention", 
                "La colonne Valeur est requise pour vérifier la propagation.\n"
                "Décochez 'Vérifier la propagation' pour une consultation simple."
            )
            return

        # Validation des colonnes
        is_valid, error_msg = self.csv_handler.validate_columns(
            domain_col, type_col, value_col
        )
        if not is_valid:
            messagebox.showwarning("Attention", error_msg)
            return

        # Effacer la prévisualisation
        for item in self.preview_tree.get_children():
            self.preview_tree.delete(item)

        # Remplir avec les données
        preview_data = self.csv_handler.get_preview_data(
            domain_col, type_col, value_col, UI_CONFIG["preview_limit"]
        )

        for record in preview_data:
            self.preview_tree.insert(
                "", tk.END, values=(record["domain"], record["type"], record["value"])
            )

        self.preview_frame.grid()
        self.update_check_button_state()
        self.log(MESSAGES["preview_records"].format(count=len(preview_data)), "info")

    def add_manual_record(self):
        """Ajoute un enregistrement saisi manuellement"""
        domain = self.manual_domain_entry.get().strip()
        record_type = self.manual_type_combo.get().strip()
        value = self.manual_value_entry.get().strip()

        if not domain:
            messagebox.showwarning("Attention", "Veuillez saisir un domaine")
            return

        if not record_type:
            messagebox.showwarning("Attention", "Veuillez sélectionner un type")
            return

        # Ajouter à la liste
        record = {"domain": domain, "type": record_type, "value": value if value else None}
        self.manual_records.append(record)

        # Ajouter à l'affichage
        self.manual_tree.insert("", tk.END, values=(domain, record_type, value))

        # Effacer les champs
        self.manual_domain_entry.delete(0, tk.END)
        self.manual_value_entry.delete(0, tk.END)
        self.manual_type_combo.set("A")

        # Mettre à jour le compteur
        self.update_manual_count()

        # Mettre à jour l'état du bouton de vérification
        self.update_check_button_state()

        self.log(f"✅ Enregistrement ajouté: {domain} ({record_type})\n", "success")

    def remove_manual_record(self):
        """Supprime l'enregistrement sélectionné"""
        selection = self.manual_tree.selection()
        if not selection:
            messagebox.showwarning("Attention", "Veuillez sélectionner un enregistrement à supprimer")
            return

        # Récupérer les valeurs de l'élément sélectionné
        item = self.manual_tree.item(selection[0])
        values = item["values"]

        # Trouver et supprimer de la liste
        for i, record in enumerate(self.manual_records):
            if (
                record["domain"] == values[0]
                and record["type"] == values[1]
                and (record["value"] or "") == values[2]
            ):
                self.manual_records.pop(i)
                break

        # Supprimer de l'affichage
        self.manual_tree.delete(selection[0])

        # Mettre à jour le compteur
        self.update_manual_count()

        # Mettre à jour l'état du bouton de vérification
        self.update_check_button_state()

        self.log(f"🗑️ Enregistrement supprimé: {values[0]} ({values[1]})\n", "info")

    def clear_manual_records(self):
        """Efface tous les enregistrements manuels"""
        if not self.manual_records:
            return

        if messagebox.askyesno(
            "Confirmation", "Voulez-vous vraiment effacer tous les enregistrements manuels ?"
        ):
            self.manual_records.clear()
            for item in self.manual_tree.get_children():
                self.manual_tree.delete(item)

            self.update_manual_count()
            self.update_check_button_state()
            self.log("🧹 Tous les enregistrements manuels ont été effacés\n", "info")

    def update_manual_count(self):
        """Met à jour le compteur d'enregistrements manuels"""
        count = len(self.manual_records)
        self.manual_count_label.config(text=f"{count} enregistrement(s)")

    def update_check_button_state(self):
        """Met à jour l'état du bouton de vérification"""
        # Activer le bouton si on a des enregistrements CSV ou manuels
        has_csv = hasattr(self, 'csv_handler') and self.csv_handler.get_row_count() > 0
        has_manual = len(self.manual_records) > 0

        if has_csv or has_manual:
            self.check_button.config(state="normal")
        else:
            self.check_button.config(state="disabled")

    def start_check(self):
        """Démarre la vérification DNS"""
        if self.is_checking:
            return

        # Vérifier qu'au moins un serveur DNS est sélectionné
        selected_servers = self.get_selected_dns_servers()
        if not selected_servers:
            messagebox.showwarning(
                "Attention", 
                "Veuillez sélectionner au moins un serveur DNS à interroger."
            )
            return

        # Collecter tous les enregistrements à vérifier
        records = []

        # Ajouter les enregistrements CSV si présents
        if self.csv_handler.get_row_count() > 0:
            domain_col = self.domain_combo.get()
            type_col = self.type_combo.get()
            value_col = self.value_combo.get() if self.check_propagation_var.get() else None

            # Validation des colonnes CSV
            if not domain_col or not type_col:
                messagebox.showwarning("Attention", "Les colonnes Domain et Type sont requises")
                return

            if self.check_propagation_var.get() and not value_col:
                messagebox.showwarning(
                    "Attention",
                    "La colonne Valeur est requise pour vérifier la propagation.\n"
                    "Décochez 'Vérifier la propagation' pour une consultation simple."
                )
                return

            is_valid, error_msg = self.csv_handler.validate_columns(
                domain_col, type_col, value_col
            )
            if not is_valid:
                messagebox.showwarning("Attention", error_msg)
                return

            csv_records = self.csv_handler.get_mapped_records(domain_col, type_col, value_col)
            records.extend(csv_records)

        # Ajouter les enregistrements manuels
        records.extend(self.manual_records)

        if not records:
            messagebox.showwarning(
                "Attention", "Aucun enregistrement à vérifier. Chargez un CSV ou ajoutez des enregistrements manuellement."
            )
            return

        self.is_checking = True
        self.check_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.progress.start()

        self.results_text.delete(1.0, tk.END)
        self.log(MESSAGES["check_started"], "bold")

        # Afficher le mode de vérification
        has_propagation_check = any(r.get("value") for r in records)
        if has_propagation_check:
            self.log("🔍 Mode: Vérification de propagation DNS\n", "info")
        else:
            self.log("📖 Mode: Consultation simple (sans vérification de propagation)\n", "info")

        # Afficher le nombre d'enregistrements de chaque source
        csv_count = len(records) - len(self.manual_records)
        manual_count = len(self.manual_records)
        if csv_count > 0 and manual_count > 0:
            self.log(f"📋 {csv_count} enregistrement(s) CSV + {manual_count} enregistrement(s) manuel(s)\n", "info")
        elif csv_count > 0:
            self.log(f"📋 {csv_count} enregistrement(s) CSV\n", "info")
        else:
            self.log(f"✍️ {manual_count} enregistrement(s) manuel(s)\n", "info")

        # Afficher les serveurs DNS sélectionnés
        server_names = [name for _, name in selected_servers]
        self.log(f"🌐 Serveurs DNS: {', '.join(server_names)}\n", "info")

        # Créer un nouveau DNSChecker avec les serveurs sélectionnés
        self.dns_checker = DNSChecker(dns_servers=selected_servers)

        # Lancer la vérification dans un thread
        self.dns_checker.check_records_threaded(records, self._progress_callback)

    def stop_check(self):
        """Arrête la vérification"""
        self.dns_checker.stop_check()
        self.is_checking = False
        self.stop_button.config(state="disabled")
        self.log(MESSAGES["check_stopped"], "warning")

    def _progress_callback(self, event_type: str, data: Dict[str, Any]):
        """Callback pour les mises à jour de progression"""
        self.ui_queue.put((event_type, data))

    def check_queue(self):
        """Vérifie la queue pour les mises à jour UI"""
        try:
            while True:
                event_type, data = self.ui_queue.get_nowait()

                if event_type == "progress":
                    self._handle_progress_update(data)
                elif event_type == "result":
                    self._handle_result_update(data)
                elif event_type == "completed":
                    self._handle_completion(data)

        except queue.Empty:
            pass

        self.root.after(100, self.check_queue)

    def _handle_progress_update(self, data: Dict[str, Any]):
        """Gère les mises à jour de progression"""
        self.log("=" * 60 + "\n", "bold")
        self.log(
            MESSAGES["checking_record"].format(
                current=data["current"],
                total=data["total"],
                domain=data["domain"],
                type=data["record_type"],
            ),
            "info",
        )

    def _handle_result_update(self, data: Dict[str, Any]):
        """Gère les mises à jour de résultats"""
        for dns_name, result in data["results"].items():
            values = result["values"]
            if data["expected_value"]:
                if result["propagated"]:
                    self.log(f"  ✅ {dns_name}: {', '.join(values)}\n", "success")
                else:
                    self.log(f"  ⏳ {dns_name}: {', '.join(values)}\n", "warning")
            else:
                self.log(f"  ℹ️  {dns_name}: {', '.join(values)}\n", "info")

        if data["expected_value"]:
            percent = data["propagation_percent"]
            if data["fully_propagated"]:
                self.log(
                    MESSAGES["propagation_complete"].format(percent=percent), "success"
                )
            else:
                self.log(
                    MESSAGES["propagation_partial"].format(percent=percent), "warning"
                )

    def _handle_completion(self, data: Dict[str, Any]):
        """Gère la fin de la vérification"""
        self.progress.stop()
        self.check_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.is_checking = False

        # Stocker tous les résultats pour le filtrage
        self.all_results = data["results"]

        # Afficher la section de filtrage
        self.filter_frame.grid()

        # Réinitialiser les filtres
        self.clear_filters()

        # Résumé final
        self.log("\n" + "=" * 60 + "\n", "bold")
        self.log(MESSAGES["final_summary"], "bold")
        self.log("=" * 60 + "\n", "bold")
        self.log(MESSAGES["total_checked"].format(total=data["total_checked"]), "info")
        self.log(
            MESSAGES["full_propagation"].format(
                propagated=data["fully_propagated"], total=data["total_checked"]
            ),
            (
                "success"
                if data["fully_propagated"] == data["total_checked"]
                else "warning"
            ),
        )

        # Message pour informer l'utilisateur des filtres
        self.log("\n💡 Utilisez les filtres ci-dessus pour affiner les résultats\n", "info")

    def log(self, text: str, tag: Optional[str] = None):
        """Ajoute du texte aux résultats"""
        self.results_text.insert(tk.END, text, tag)
        self.results_text.see(tk.END)
        self.results_text.update()

    def apply_filters_to_results(self):
        """Applique les filtres aux résultats stockés"""
        if not self.all_results:
            return

        # Récupérer les types d'enregistrements sélectionnés
        selected_types = [
            record_type
            for record_type, var in self.filter_types.items()
            if var.get()
        ]

        # Récupérer le filtre prédéfini
        preset_filter = self.preset_filter_var.get()
        if preset_filter == "none":
            preset_filter = None

        # Récupérer le filtre de contenu
        content_filter = self.content_filter_entry.get().strip()
        if not content_filter:
            content_filter = None

        # Appliquer les filtres
        filtered_results = self.dns_filter.apply_filters(
            self.all_results,
            record_types=selected_types if selected_types else None,
            content_filter=content_filter,
            preset_filter=preset_filter,
        )

        # Mettre à jour l'affichage
        self.display_filtered_results(filtered_results)

        # Mettre à jour le label de statut
        self.filter_status_label.config(
            text=f"📊 {len(filtered_results)} résultat(s) sur {len(self.all_results)} total"
        )

    def clear_filters(self):
        """Efface tous les filtres"""
        # Réinitialiser les checkboxes de types
        for var in self.filter_types.values():
            var.set(True)

        # Réinitialiser le filtre prédéfini
        self.preset_filter_var.set("none")

        # Effacer le champ de recherche
        self.content_filter_entry.delete(0, tk.END)

        # Réappliquer les filtres (affichera tous les résultats)
        self.apply_filters_to_results()

    def display_filtered_results(self, results: List[Dict[str, Any]]):
        """Affiche les résultats filtrés dans la zone de texte"""
        self.results_text.delete(1.0, tk.END)

        if not results:
            self.log("Aucun résultat ne correspond aux filtres appliqués.\n", "warning")
            return

        for idx, result in enumerate(results):
            self.log("=" * 60 + "\n", "bold")
            self.log(
                f"🔍 [{idx + 1}/{len(results)}] {result['domain']} ({result['record_type']})\n",
                "info",
            )

            for dns_name, dns_data in result["results"].items():
                values = dns_data.get("values", [])
                if result.get("expected_value"):
                    if dns_data.get("propagated"):
                        self.log(f"  ✅ {dns_name}: {', '.join(values)}\n", "success")
                    else:
                        self.log(f"  ⏳ {dns_name}: {', '.join(values)}\n", "warning")
                else:
                    self.log(f"  ℹ️  {dns_name}: {', '.join(values)}\n", "info")

            if result.get("expected_value"):
                percent = result.get("propagation_percent", 0)
                if result.get("fully_propagated"):
                    self.log(
                        f"\n📊 Propagation: {percent:.0f}% ✅ COMPLET\n", "success"
                    )
                else:
                    self.log(
                        f"\n📊 Propagation: {percent:.0f}% ⏳ EN COURS\n", "warning"
                    )

    def show_context_menu(self, event):
        """Affiche le menu contextuel"""
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

    def copy_cell_value(self, column_index: int):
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
