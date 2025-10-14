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
from typing import Any, Dict, Optional

try:
    from .config import MESSAGES, TEXT_TAGS, UI_CONFIG
    from .csv_handler import CSVHandler
    from .dns_checker import DNSChecker
except ImportError:
    from config import MESSAGES, TEXT_TAGS, UI_CONFIG
    from csv_handler import CSVHandler
    from dns_checker import DNSChecker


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

        # Variables d'état
        self.column_mapping = {}
        self.ui_queue = queue.Queue()
        self.is_checking = False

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
        self._setup_mapping_section(main_frame)
        self._setup_preview_section(main_frame)
        self._setup_control_section(main_frame)
        self._setup_results_section(main_frame)

        # Configuration du redimensionnement
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(5, weight=1)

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

    def _setup_mapping_section(self, parent):
        """Configure la section de mapping des colonnes"""
        self.mapping_frame = ttk.LabelFrame(
            parent, text="🔗 Mapping des colonnes", padding="10"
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

    def _setup_preview_section(self, parent):
        """Configure la section de prévisualisation"""
        self.preview_frame = ttk.LabelFrame(
            parent, text="👁️ Prévisualisation des données", padding="10"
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

    def _setup_control_section(self, parent):
        """Configure la section des contrôles"""
        button_frame = ttk.Frame(parent)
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
        self.progress = ttk.Progressbar(parent, mode="indeterminate")
        self.progress.grid(
            row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

    def _setup_results_section(self, parent):
        """Configure la section des résultats"""
        results_frame = ttk.LabelFrame(parent, text="📊 Résultats", padding="10")
        results_frame.grid(
            row=5, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S)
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

    def preview_data(self):
        """Prévisualise les données mappées"""
        domain_col = self.domain_combo.get()
        type_col = self.type_combo.get()
        value_col = self.value_combo.get()

        # Validation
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
        self.check_button.config(state="normal")
        self.log(MESSAGES["preview_records"].format(count=len(preview_data)), "info")

    def start_check(self):
        """Démarre la vérification DNS"""
        if self.is_checking:
            return

        domain_col = self.domain_combo.get()
        type_col = self.type_combo.get()
        value_col = self.value_combo.get()

        # Validation
        is_valid, error_msg = self.csv_handler.validate_columns(
            domain_col, type_col, value_col
        )
        if not is_valid:
            messagebox.showwarning("Attention", error_msg)
            return

        self.is_checking = True
        self.check_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.progress.start()

        self.results_text.delete(1.0, tk.END)
        self.log(MESSAGES["check_started"], "bold")

        # Obtenir les enregistrements à vérifier
        records = self.csv_handler.get_mapped_records(domain_col, type_col, value_col)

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

    def log(self, text: str, tag: Optional[str] = None):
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
