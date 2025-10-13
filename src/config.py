"""
Configuration et constantes pour DNSchecker
"""

# Serveurs DNS par défaut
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

# Configuration de l'interface
UI_CONFIG = {
    "window_title": "Analyseur de Propagation DNS",
    "window_size": "1000x700",
    "theme": "clam",
    "preview_limit": 50,  # Nombre max de lignes dans la prévisualisation
}

# Configuration DNS
DNS_CONFIG = {
    "timeout": 3,
    "lifetime": 3,
    "supported_record_types": ["A", "AAAA", "CNAME", "MX", "TXT", "NS", "SOA", "PTR"],
}

# Messages et textes de l'interface
MESSAGES = {
    "no_file_loaded": "Aucun fichier chargé",
    "file_loaded": "✅ {filename} ({count} lignes)",
    "columns_available": "📋 Colonnes disponibles: {columns}",
    "file_loaded_success": "✅ Fichier chargé avec succès!",
    "preview_records": "👁️ Prévisualisation: {count} enregistrements valides trouvés",
    "check_started": "🚀 Démarrage de la vérification DNS...\n",
    "check_stopped": "\n⏹️ Vérification arrêtée par l'utilisateur",
    "checking_record": "🔍 [{current}/{total}] Vérification: {domain} ({type})\n",
    "propagation_complete": "\n📊 Propagation: {percent:.0f}% ✅ COMPLET\n",
    "propagation_partial": "\n📊 Propagation: {percent:.0f}% ⏳ EN COURS\n",
    "final_summary": "📈 RÉSUMÉ FINAL\n",
    "total_checked": "Total vérifié: {total}\n",
    "full_propagation": "Propagation complète (100%): {propagated}/{total}\n",
}

# Configuration des tags de coloration
TEXT_TAGS = {
    "success": {"foreground": "green"},
    "warning": {"foreground": "orange"},
    "error": {"foreground": "red"},
    "info": {"foreground": "blue"},
    "bold": {"font": ("TkDefaultFont", 10, "bold")},
}

# Auto-détection des colonnes
COLUMN_DETECTION = {
    "domain": ["domain", "nom", "name", "host", "hostname"],
    "type": ["type", "record_type", "rec_type"],
    "value": ["value", "valeur", "cible", "target", "data", "content"],
}
