# DNSchecker - Version Modulaire

## 📁 Structure du Projet

La version modulaire de DNSchecker est organisée en modules séparés pour une meilleure maintenabilité :

```
DNSchecker/
├── main.py              # Point d'entrée principal
├── gui.py               # Interface graphique
├── dns_checker.py       # Logique de vérification DNS
├── csv_handler.py       # Gestion des fichiers CSV
├── config.py            # Configuration et constantes
├── requirements.txt     # Dépendances Python
├── build_modular.bat    # Script de construction
└── DNSchecker_modular.spec  # Configuration PyInstaller
```

## 🔧 Modules

### `config.py`
- **Serveurs DNS** : Liste des serveurs DNS utilisés pour les vérifications
- **Configuration UI** : Paramètres de l'interface (taille, thème, etc.)
- **Messages** : Tous les textes de l'interface centralisés
- **Détection automatique** : Mots-clés pour la détection des colonnes CSV

### `csv_handler.py`
- **Chargement CSV** : Gestion des fichiers CSV avec détection d'encodage
- **Validation** : Vérification de la validité des colonnes sélectionnées
- **Auto-détection** : Détection intelligente des colonnes domain/type/value
- **Prévisualisation** : Génération des données de prévisualisation

### `dns_checker.py`
- **Requêtes DNS** : Interrogation des serveurs DNS
- **Vérification par lots** : Traitement de multiples enregistrements
- **Threading** : Exécution en arrière-plan sans bloquer l'UI
- **Callbacks** : Communication avec l'interface via des callbacks

### `gui.py`
- **Interface utilisateur** : Tous les composants graphiques
- **Gestion des événements** : Interactions utilisateur
- **Mise à jour temps réel** : Affichage des résultats en direct
- **Menu contextuel** : Fonctions de copie et d'export

### `main.py`
- **Point d'entrée** : Initialisation et lancement de l'application

## 🚀 Utilisation

### Exécution en mode développement
```bash
python main.py
```

### Construction de l'exécutable
```bash
build_modular.bat
```

## ✨ Avantages de la Structure Modulaire

1. **Maintenabilité** : Code organisé et facile à modifier
2. **Réutilisabilité** : Modules indépendants réutilisables
3. **Testabilité** : Chaque module peut être testé séparément
4. **Évolutivité** : Ajout facile de nouvelles fonctionnalités
5. **Lisibilité** : Code plus clair et mieux documenté

## 🔄 Migration depuis l'ancienne version

L'ancienne version monolithique (`DNSchecker.py`) reste fonctionnelle. La nouvelle version modulaire offre :

- **Même fonctionnalité** : Toutes les fonctions existantes sont préservées
- **Performance améliorée** : Meilleure organisation du code
- **Facilité de maintenance** : Modifications plus simples
- **Base pour futures améliorations** : Structure prête pour de nouvelles fonctionnalités

## 🛠️ Prochaines Améliorations Possibles

Grâce à la structure modulaire, il sera maintenant facile d'ajouter :

1. **Parallélisation** des requêtes DNS (modification de `dns_checker.py`)
2. **Nouveaux formats d'export** (extension de `csv_handler.py`)
3. **Thèmes personnalisés** (modification de `config.py`)
4. **Plugins** pour nouveaux types d'enregistrements
5. **API REST** (nouveau module `api.py`)
6. **Tests automatisés** (nouveau dossier `tests/`)

## 📋 Configuration

Tous les paramètres sont centralisés dans `config.py` :

- **Serveurs DNS** : Ajout/suppression facile de serveurs
- **Timeouts** : Configuration des délais d'attente
- **Interface** : Personnalisation de l'apparence
- **Messages** : Traduction ou modification des textes
