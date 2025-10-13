# 🚀 Système CI/CD DNSchecker

## 📋 Vue d'ensemble

Ce projet dispose maintenant d'un système CI/CD complet avec des scripts PowerShell pour automatiser :

- ✅ **Tests unitaires** automatisés
- 🔍 **Analyse de code** (linting, formatage, sécurité)
- 🏗️ **Construction** des exécutables
- 📊 **Rapports** détaillés
- 🔄 **Pipeline** complet d'intégration continue

## 🛠️ Installation et Configuration

### 1. Configuration initiale
```powershell
# Configuration automatique de l'environnement
.\scripts\setup_dev.ps1

# Ou avec le Makefile PowerShell
.\Makefile.ps1 setup
```

### 2. Vérification de l'installation
```powershell
# Test rapide
.\Makefile.ps1 check
```

## 🎯 Utilisation Quotidienne

### Commandes Makefile (Recommandé)

```powershell
# Aide et liste des commandes
.\Makefile.ps1 help

# Développement
.\Makefile.ps1 dev          # Lancer l'app en mode dev
.\Makefile.ps1 test         # Exécuter les tests
.\Makefile.ps1 lint         # Analyser le code
.\Makefile.ps1 format       # Formater automatiquement le code
.\Makefile.ps1 build        # Construire les exécutables

# Vérifications
.\Makefile.ps1 check        # Tests + lint rapide
.\Makefile.ps1 clean        # Nettoyer les fichiers temporaires

# Release
.\Makefile.ps1 pipeline     # Pipeline CI/CD complet
.\Makefile.ps1 release      # Préparer une release
```

### Scripts Individuels

```powershell
# Tests
.\scripts\run_tests.ps1                    # Tests de base
.\scripts\run_tests.ps1 -Verbose          # Tests avec détails
.\scripts\run_tests.ps1 -Coverage         # Tests avec couverture

# Linting
.\scripts\run_linting.ps1                  # Analyse du code
.\scripts\run_linting.ps1 -Fix            # Correction automatique
.\scripts\run_linting.ps1 -Strict         # Analyse stricte avec MyPy

# Construction
.\scripts\build_all.ps1                    # Construction standard
.\scripts\build_all.ps1 -Clean            # Construction propre
.\scripts\build_all.ps1 -Verbose          # Construction avec détails

# Pipeline complet
.\scripts\ci_cd_pipeline.ps1              # Pipeline standard
.\scripts\ci_cd_pipeline.ps1 -Clean -Strict  # Pipeline strict et propre
```

## 📊 Structure des Tests

```
tests/
├── __init__.py
├── test_config.py          # Tests de configuration
├── test_csv_handler.py     # Tests de gestion CSV
└── test_dns_checker.py     # Tests de vérification DNS
```

### Exécution des tests

```powershell
# Tous les tests
python -m unittest discover tests/

# Test spécifique
python -m unittest tests.test_config

# Avec pytest (si installé)
pytest tests/ -v
```

## 🔍 Outils d'Analyse

### 1. **Black** - Formatage du code
```powershell
black --line-length 88 .
black --check .  # Vérification sans modification
```

### 2. **isort** - Tri des imports
```powershell
isort --profile black .
isort --check-only --profile black .
```

### 3. **Flake8** - Analyse statique
```powershell
flake8 --max-line-length=88 --extend-ignore=E203,W503 .
```

### 4. **MyPy** - Vérification des types
```powershell
mypy --ignore-missing-imports *.py
```

### 5. **Bandit** - Sécurité
```powershell
bandit -r . --exclude ./venv,./build,./dist
```

## 📈 Rapports

Tous les rapports sont générés dans le répertoire `reports/` :

- `test_report_YYYYMMDD_HHMMSS.md` - Rapports de tests
- `lint_report_YYYYMMDD_HHMMSS.md` - Rapports d'analyse
- `build_report_YYYYMMDD_HHMMSS.md` - Rapports de construction
- `pipeline_report_YYYYMMDD_HHMMSS.md` - Rapports de pipeline

## 🔄 Pipeline CI/CD

Le pipeline complet exécute les étapes suivantes :

1. **Environment Check** - Vérification de l'environnement
2. **Unit Tests** - Tests unitaires
3. **Code Linting** - Analyse du code
4. **Security Scan** - Analyse de sécurité
5. **Build Executables** - Construction des exécutables
6. **Integration Tests** - Tests d'intégration
7. **Documentation** - Génération de la documentation

### Exécution du pipeline

```powershell
# Pipeline standard
.\scripts\ci_cd_pipeline.ps1

# Pipeline avec options
.\scripts\ci_cd_pipeline.ps1 -Clean -Strict -Fix

# Pipeline partiel
.\scripts\ci_cd_pipeline.ps1 -SkipTests -SkipBuild
```

## 🎯 Workflow de Développement Recommandé

### 1. Avant de commencer à coder
```powershell
.\Makefile.ps1 check    # Vérification rapide
```

### 2. Pendant le développement
```powershell
.\Makefile.ps1 test     # Tests fréquents
.\Makefile.ps1 format   # Formatage automatique
```

### 3. Avant de committer
```powershell
.\Makefile.ps1 pipeline # Pipeline complet
```

### 4. Pour une release
```powershell
.\Makefile.ps1 release  # Préparation complète
```

## 🔧 Configuration

### Variables d'environnement
Le fichier `scripts\.env` contient la configuration :
```
VENV_PATH=venv\Scripts\Activate.ps1
REPORTS_DIR=reports
DOCS_DIR=docs
LOGS_DIR=logs
```

### Personnalisation
- **Serveurs DNS** : Modifier `config.py`
- **Règles de linting** : Modifier les paramètres dans les scripts
- **Tests** : Ajouter de nouveaux tests dans `tests/`

## 🐛 Dépannage

### Problème de politique d'exécution PowerShell
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Environnement virtuel manquant
```powershell
.\scripts\setup_dev.ps1 -Force
```

### Dépendances manquantes
```powershell
pip install -r requirements.txt
pip install pytest flake8 black isort mypy bandit pyinstaller
```

### Tests qui échouent
```powershell
.\scripts\run_tests.ps1 -Verbose  # Pour voir les détails
```

## 📚 Ressources

- **Architecture modulaire** : `README_MODULAR.md`
- **Documentation exécutable** : `README_EXE.md`
- **Configuration** : `config.py`
- **Tests** : Répertoire `tests/`
- **Scripts** : Répertoire `scripts/`
- **Rapports** : Répertoire `reports/`

## 🎉 Avantages du Système CI/CD

1. **Qualité** : Tests automatisés et analyse de code
2. **Consistance** : Formatage et style uniformes
3. **Sécurité** : Analyse de vulnérabilités
4. **Traçabilité** : Rapports détaillés de chaque étape
5. **Productivité** : Automatisation des tâches répétitives
6. **Fiabilité** : Construction reproductible
7. **Documentation** : Génération automatique

---

*Ce système CI/CD transforme votre workflow de développement en un processus professionnel, automatisé et fiable !* 🚀
