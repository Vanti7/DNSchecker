# Script de configuration de l'environnement de développement
param(
    [switch]$Force,
    [switch]$SkipVenv
)

Write-Host "========================================" -ForegroundColor Green
Write-Host "🛠️  Configuration Environnement DNSchecker" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

# Vérifier Python
Write-Host "🐍 Vérification de Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "   ✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Python non trouvé. Veuillez installer Python 3.7+" -ForegroundColor Red
    exit 1
}

# Créer l'environnement virtuel si nécessaire
if (-not $SkipVenv) {
    Write-Host ""
    Write-Host "📦 Configuration de l'environnement virtuel..." -ForegroundColor Yellow
    
    if ((Test-Path "venv") -and -not $Force) {
        Write-Host "   ⚠️  L'environnement virtuel existe déjà" -ForegroundColor Yellow
        Write-Host "   Utilisez -Force pour le recréer" -ForegroundColor Gray
    } else {
        if (Test-Path "venv") {
            Write-Host "   🗑️  Suppression de l'ancien environnement..." -ForegroundColor Gray
            Remove-Item -Path "venv" -Recurse -Force
        }
        
        Write-Host "   🔨 Création de l'environnement virtuel..." -ForegroundColor Gray
        python -m venv venv
        
        if (Test-Path "venv\Scripts\Activate.ps1") {
            Write-Host "   ✅ Environnement virtuel créé" -ForegroundColor Green
        } else {
            Write-Host "   ❌ Échec de création de l'environnement virtuel" -ForegroundColor Red
            exit 1
        }
    }
    
    # Activer l'environnement virtuel
    Write-Host "   🚀 Activation de l'environnement virtuel..." -ForegroundColor Gray
    & "venv\Scripts\Activate.ps1"
}

# Installer les dépendances
Write-Host ""
Write-Host "📚 Installation des dépendances..." -ForegroundColor Yellow

# Dépendances principales
if (Test-Path "requirements.txt") {
    Write-Host "   📋 Installation depuis requirements.txt..." -ForegroundColor Gray
    pip install -r requirements.txt
} else {
    Write-Host "   📥 Installation des dépendances de base..." -ForegroundColor Gray
    pip install dnspython==2.4.2
}

# Dépendances de développement
Write-Host "   🔧 Installation des outils de développement..." -ForegroundColor Gray
$devPackages = @(
    "pytest",
    "pytest-cov",
    "flake8",
    "black",
    "isort",
    "mypy",
    "bandit",
    "pyinstaller"
)

foreach ($package in $devPackages) {
    Write-Host "      Installing $package..." -ForegroundColor DarkGray
    pip install $package --quiet
}

# Créer les répertoires nécessaires
Write-Host ""
Write-Host "📁 Création des répertoires..." -ForegroundColor Yellow

$directories = @("reports", "docs", "logs")
foreach ($dir in $directories) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir | Out-Null
        Write-Host "   ✅ Créé: $dir" -ForegroundColor Green
    } else {
        Write-Host "   ℹ️  Existe: $dir" -ForegroundColor Gray
    }
}

# Créer un fichier de configuration Git (si Git est disponible)
Write-Host ""
Write-Host "🔧 Configuration Git..." -ForegroundColor Yellow

if (Get-Command git -ErrorAction SilentlyContinue) {
    # Créer .gitignore si nécessaire
    if (-not (Test-Path ".gitignore")) {
        $gitignoreContent = @"
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Project specific
reports/
logs/
*.log
*.spec.bak

# Temporary files
*.tmp
*.temp
"@
        $gitignoreContent | Out-File -FilePath ".gitignore" -Encoding UTF8
        Write-Host "   ✅ .gitignore créé" -ForegroundColor Green
    } else {
        Write-Host "   ℹ️  .gitignore existe déjà" -ForegroundColor Gray
    }
} else {
    Write-Host "   ⚠️  Git non disponible" -ForegroundColor Yellow
}

# Créer un fichier de configuration pour les scripts
Write-Host ""
Write-Host "⚙️  Configuration des scripts..." -ForegroundColor Yellow

$configContent = @"
# Configuration DNSchecker Development Environment
# Généré automatiquement le $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")

# Chemins
VENV_PATH=venv\Scripts\Activate.ps1
REPORTS_DIR=reports
DOCS_DIR=docs
LOGS_DIR=logs

# Versions
PYTHON_VERSION=$((python --version 2>&1).Split()[1])
SETUP_DATE=$(Get-Date -Format "yyyy-MM-dd HH:mm:ss")

# Outils installés
$(foreach ($pkg in $devPackages) { "DEV_TOOL_$($pkg.ToUpper().Replace('-', '_'))=installed" })
"@

$configContent | Out-File -FilePath "scripts\.env" -Encoding UTF8
Write-Host "   ✅ Configuration sauvegardée dans scripts\.env" -ForegroundColor Green

# Rendre les scripts exécutables (définir la politique d'exécution si nécessaire)
Write-Host ""
Write-Host "🔐 Vérification des permissions PowerShell..." -ForegroundColor Yellow

$executionPolicy = Get-ExecutionPolicy
if ($executionPolicy -eq "Restricted") {
    Write-Host "   ⚠️  Politique d'exécution restrictive détectée" -ForegroundColor Yellow
    Write-Host "   💡 Pour exécuter les scripts, utilisez:" -ForegroundColor Cyan
    Write-Host "      Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser" -ForegroundColor Gray
} else {
    Write-Host "   ✅ Politique d'exécution: $executionPolicy" -ForegroundColor Green
}

# Test rapide
Write-Host ""
Write-Host "🧪 Test rapide de l'environnement..." -ForegroundColor Yellow

try {
    $testResult = python -c "import dns.resolver; print('DNS module OK')" 2>&1
    if ($testResult -like "*DNS module OK*") {
        Write-Host "   ✅ Module DNS fonctionnel" -ForegroundColor Green
    } else {
        Write-Host "   ❌ Problème avec le module DNS" -ForegroundColor Red
    }
} catch {
    Write-Host "   ❌ Erreur lors du test" -ForegroundColor Red
}

# Résumé final
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "✅ CONFIGURATION TERMINÉE" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

Write-Host ""
Write-Host "🚀 Prochaines étapes:" -ForegroundColor Cyan
Write-Host "   1. Exécuter les tests: .\scripts\run_tests.ps1" -ForegroundColor Gray
Write-Host "   2. Analyser le code: .\scripts\run_linting.ps1" -ForegroundColor Gray
Write-Host "   3. Construire l'app: .\scripts\build_all.ps1" -ForegroundColor Gray
Write-Host "   4. Pipeline complet: .\scripts\ci_cd_pipeline.ps1" -ForegroundColor Gray

Write-Host ""
Write-Host "📚 Documentation disponible:" -ForegroundColor Cyan
Write-Host "   - README_MODULAR.md : Architecture modulaire" -ForegroundColor Gray
Write-Host "   - docs/ : Documentation générée" -ForegroundColor Gray
Write-Host "   - reports/ : Rapports d'analyse" -ForegroundColor Gray

Write-Host ""
Write-Host "🎉 Environnement prêt pour le développement!" -ForegroundColor Green
