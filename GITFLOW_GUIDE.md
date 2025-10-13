# 🔄 Guide GitFlow et Versioning Automatique

## 📋 Vue d'ensemble

Ce projet utilise un **workflow GitFlow automatisé** avec :

- 🏷️ **Versioning sémantique automatique**
- 🚀 **Staging automatique** sur branche `dev`
- 🎯 **Release automatique** sur branche `main`
- 📦 **Construction et déploiement** automatisés

## 🌳 Structure des Branches

```
main (production)     ←── Release automatique
  ↑
dev (staging)         ←── Staging automatique
  ↑
feature/xxx           ←── Développement
bugfix/xxx            ←── Corrections
hotfix/xxx            ←── Corrections urgentes
```

## 🏷️ Versioning Sémantique Automatique

### 📝 Commits Conventionnels

Le système analyse vos commits pour déterminer automatiquement la version :

#### 🔴 **MAJOR** (x.0.0) - Changements incompatibles
```bash
git commit -m "feat!: nouvelle API incompatible"
git commit -m "BREAKING CHANGE: suppression de l'ancienne API"
git commit -m "major: refactoring complet"
```

#### 🟡 **MINOR** (x.y.0) - Nouvelles fonctionnalités
```bash
git commit -m "feat: ajout export JSON"
git commit -m "feat(dns): support IPv6"
git commit -m "feature: nouvelle interface graphique"
```

#### 🟢 **PATCH** (x.y.z) - Corrections de bugs
```bash
git commit -m "fix: correction timeout DNS"
git commit -m "fix(csv): gestion encodage UTF-8"
git commit -m "bugfix: résolution crash au démarrage"
```

### 🛠️ Commandes de Versioning

```powershell
# Voir la version actuelle
.\Makefile.ps1 version -Info

# Bump automatique basé sur les commits
.\Makefile.ps1 bump

# Bump sans créer de tag Git
.\Makefile.ps1 bump -NoTag

# Utilisation directe du script
.\scripts\version.ps1 -Info
.\scripts\version.ps1 -Bump
```

### 📊 Exemple de Versioning

```
Version actuelle: 1.2.3

Nouveaux commits:
- fix: correction bug CSV        → 1.2.4 (PATCH)
- feat: export JSON             → 1.3.0 (MINOR)  
- BREAKING CHANGE: nouvelle API → 2.0.0 (MAJOR)
```

## 🚀 Workflow de Développement

### 1. 🌟 **Développement de Fonctionnalité**

```bash
# Créer une branche feature
git checkout dev
git pull origin dev
git checkout -b feature/export-json

# Développer avec commits conventionnels
git commit -m "feat: ajout structure export JSON"
git commit -m "feat: implémentation export complet"
git commit -m "test: ajout tests export JSON"

# Pousser et créer PR vers dev
git push origin feature/export-json
# → Créer PR: feature/export-json → dev
```

### 2. 🧪 **Staging Automatique (dev)**

Quand vous mergez vers `dev` :

```bash
# Merge de la PR feature → dev
# ✅ DÉCLENCHE AUTOMATIQUEMENT :
```

**Pipeline Staging :**
1. 🔍 **Analyse de version** - Calcul automatique de la nouvelle version
2. 🧪 **Tests complets** - Suite de tests complète
3. 🏗️ **Construction** - Build de la version staging
4. 🚀 **Déploiement** - Déploiement automatique en staging
5. 📢 **Notification** - Notification d'équipe

**Résultat :**
- ✅ Version staging disponible
- ✅ Tests validés
- ✅ Artefacts générés
- ✅ Environnement de staging mis à jour

### 3. 🎯 **Release Production (main)**

Quand vous mergez `dev` → `main` :

```bash
# Merge vers production
git checkout main
git pull origin main
git merge dev
git push origin main

# ✅ DÉCLENCHE AUTOMATIQUEMENT :
```

**Pipeline Production :**
1. ✅ **Validation** - Vérification des conditions de release
2. 🧪 **Tests multi-versions** - Tests sur Python 3.8-3.11
3. 🏗️ **Construction** - Build des exécutables finaux
4. 🏷️ **Release GitHub** - Création automatique de la release
5. 📦 **Artefacts** - Upload des packages
6. 📢 **Publication** - Notification de release

**Résultat :**
- ✅ Release GitHub créée
- ✅ Tag de version automatique
- ✅ Packages téléchargeables
- ✅ Notes de release générées

## 📦 Artefacts Générés

### 🧪 **Staging (branche dev)**
```
DNSchecker_Staging_v1.2.4.zip
├── DNSchecker_Staging_v1.2.4.exe
├── README*.md
├── STAGING_INFO.md
└── VERSION.json
```

### 🎯 **Production (branche main)**
```
DNSchecker_v1.2.4.zip (Package complet)
├── DNSchecker_v1.2.4.exe          # Version modulaire
├── DNSchecker_Legacy_v1.2.4.exe   # Version originale
├── Documentation/
└── RELEASE_NOTES.md

DNSchecker_Portable_v1.2.4.zip (Portable)
└── DNSchecker_v1.2.4.exe
```

## 🔧 Configuration des Environnements

### 🧪 **Environnement Staging**

L'environnement staging est configuré dans GitHub :
- **Nom** : `staging`
- **URL** : `https://staging.dnschecker.example.com`
- **Déclencheur** : Push/PR vers `dev`
- **Rétention** : 30 jours

### 🎯 **Environnement Production**

L'environnement production :
- **Nom** : `production`
- **Releases** : GitHub Releases automatiques
- **Déclencheur** : Push vers `main`
- **Artefacts** : Permanents

## 🎯 Exemples de Workflow Complets

### 🆕 **Nouvelle Fonctionnalité**

```bash
# 1. Créer la branche
git checkout dev
git checkout -b feature/parallel-dns

# 2. Développer
git commit -m "feat: ajout parallélisation DNS"
git commit -m "test: tests parallélisation"
git commit -m "docs: documentation parallélisation"

# 3. PR vers dev
git push origin feature/parallel-dns
# → Merge PR → dev

# 4. ✅ STAGING AUTOMATIQUE
# Version calculée: 1.3.0 (MINOR pour feat:)
# Staging déployé automatiquement

# 5. Test en staging, puis PR dev → main
# → Merge PR → main

# 6. ✅ RELEASE AUTOMATIQUE
# Release v1.3.0 créée automatiquement
```

### 🐛 **Correction de Bug**

```bash
# 1. Hotfix depuis main
git checkout main
git checkout -b hotfix/csv-encoding

# 2. Corriger
git commit -m "fix: correction encodage CSV UTF-8"

# 3. PR vers dev ET main
# → dev: staging automatique (v1.2.4)
# → main: release automatique (v1.2.4)
```

## 📊 Monitoring et Notifications

### 📈 **Dashboards**
- **GitHub Actions** : Statut des pipelines
- **Releases** : Historique des versions
- **Artifacts** : Downloads et statistiques

### 📢 **Notifications**
- ✅ Staging déployé avec succès
- ❌ Échec de tests
- 🎉 Nouvelle release disponible
- 📦 Artefacts générés

## 🛠️ Commandes Utiles

```powershell
# Gestion des versions
.\Makefile.ps1 version -Info        # Info version actuelle
.\Makefile.ps1 bump                 # Bump automatique
.\Makefile.ps1 bump -NoTag          # Bump sans tag

# Développement
.\Makefile.ps1 dev                  # Lancer l'app
.\Makefile.ps1 test                 # Tests
.\Makefile.ps1 check                # Validation rapide

# Release
.\Makefile.ps1 pipeline             # Pipeline complet
.\Makefile.ps1 release              # Préparation release
```

## 🎯 Bonnes Pratiques

### ✅ **À Faire**
- Utiliser les **commits conventionnels**
- Tester en **staging** avant production
- Créer des **PR descriptives**
- Suivre le **GitFlow** (feature → dev → main)

### ❌ **À Éviter**
- Push direct sur `main`
- Commits sans préfixe conventionnel
- Merge sans tests
- Versions manuelles

---

## 🎉 Résultat

Avec ce workflow, vous avez :

- ✅ **Versioning automatique** basé sur les commits
- ✅ **Staging automatique** pour chaque changement
- ✅ **Releases automatiques** avec artefacts
- ✅ **Qualité garantie** par les tests
- ✅ **Traçabilité complète** des versions

**Développez, committez, mergez → tout le reste est automatique !** 🚀
