# 🚀 Getting Started - DNSchecker v2.0

## 🎉 Félicitations !

Votre DNSchecker a été **complètement transformé** en projet enterprise avec :

- ✅ **Architecture modulaire** professionnelle
- ✅ **Tests automatisés** (19 tests)
- ✅ **CI/CD complet** avec GitHub Actions
- ✅ **Versioning sémantique** automatique
- ✅ **GitFlow automatisé** (staging + production)
- ✅ **Structure propre** et maintenable

## 🚀 Démarrage Rapide

### 1. **Lancer l'application**
```bash
python main.py
```

### 2. **Commandes principales**
```powershell
# Voir la version actuelle
python scripts/version_manager.py --info

# Tests
python -m unittest discover tests -v

# Voir toutes les commandes
.\Makefile.ps1 help
```

## 🔄 Workflow GitFlow

### 🌟 **Développement**
```bash
# 1. Créer une feature branch depuis dev
git checkout dev
git checkout -b feature/ma-nouvelle-fonctionnalite

# 2. Développer avec commits conventionnels
git commit -m "feat: ajout de ma fonctionnalité"
git commit -m "test: tests pour ma fonctionnalité"

# 3. Push et créer PR vers dev
git push origin feature/ma-nouvelle-fonctionnalite
# → Aller sur GitHub et créer PR: feature → dev
```

### 🧪 **Staging Automatique**
```bash
# Quand vous mergez vers dev :
# ✅ Pipeline staging se déclenche automatiquement
# ✅ Version calculée automatiquement (ex: 1.1.0)
# ✅ Tests complets exécutés
# ✅ Build staging créé
# ✅ Artefacts disponibles
```

### 🎯 **Production Automatique**
```bash
# Après validation en staging, merger dev → main :
# ✅ Pipeline production se déclenche
# ✅ Tests multi-versions
# ✅ Release GitHub créée automatiquement
# ✅ Packages téléchargeables
# ✅ Tag de version automatique
```

## 📝 Commits Conventionnels

Utilisez ces préfixes pour le versioning automatique :

```bash
feat: nouvelle fonctionnalité     → MINOR (1.1.0)
fix: correction de bug           → PATCH (1.0.1)
BREAKING CHANGE: incompatible    → MAJOR (2.0.0)
feat!: changement incompatible   → MAJOR (2.0.0)
```

## 📚 Documentation

- **`QUICKSTART.md`** - Guide de démarrage rapide
- **`GITFLOW_GUIDE.md`** - Guide complet GitFlow
- **`STRUCTURE.md`** - Architecture du projet
- **`VERSIONING_AND_GITFLOW_SUMMARY.md`** - Résumé complet

## 🎯 Prochaines Étapes

1. **Testez le workflow** - Créez une feature branch
2. **Explorez les pipelines** - Regardez GitHub Actions
3. **Utilisez les commandes** - Testez le Makefile
4. **Développez** - Ajoutez vos fonctionnalités !

## 🆘 Support

- **Tests** : `python -m unittest discover tests -v`
- **Version** : `python scripts/version_manager.py --info`
- **Aide** : `.\Makefile.ps1 help`

---

## 🎉 **Votre projet est maintenant enterprise-ready !**

**Développez, committez, mergez → tout le reste est automatique !** 🚀
