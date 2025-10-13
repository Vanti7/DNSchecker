# Script PowerShell pour le linting et la validation du code
param(
    [switch]$Fix,
    [switch]$Strict,
    [string[]]$Files = @("*.py")
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🔍 Analyse et Linting du Code" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Activer l'environnement virtuel
$venvPath = "venv\Scripts\Activate.ps1"
if (Test-Path $venvPath) {
    Write-Host "📦 Activation de l'environnement virtuel..." -ForegroundColor Yellow
    & $venvPath
} else {
    Write-Host "⚠️  Environnement virtuel non trouvé" -ForegroundColor Red
    exit 1
}

# Installer les outils de linting si nécessaire
$lintingTools = @("flake8", "black", "isort", "mypy", "bandit")
foreach ($tool in $lintingTools) {
    Write-Host "📋 Vérification de $tool..." -ForegroundColor Gray
    $installed = pip show $tool 2>$null
    if (-not $installed) {
        Write-Host "📥 Installation de $tool..." -ForegroundColor Yellow
        pip install $tool
    }
}

# Créer le répertoire de rapports s'il n'existe pas
$reportsDir = "reports"
if (-not (Test-Path $reportsDir)) {
    New-Item -ItemType Directory -Path $reportsDir | Out-Null
}

Write-Host ""
Write-Host "🔍 Recherche des fichiers Python..." -ForegroundColor Green

# Trouver tous les fichiers Python
$pythonFiles = @()
foreach ($pattern in $Files) {
    $pythonFiles += Get-ChildItem -Path . -Name $pattern -Recurse | Where-Object { 
        $_ -notlike "*\venv\*" -and $_ -notlike "*\build\*" -and $_ -notlike "*\dist\*" -and $_ -notlike "*\__pycache__\*"
    }
}

if ($pythonFiles.Count -eq 0) {
    Write-Host "❌ Aucun fichier Python trouvé" -ForegroundColor Red
    exit 1
}

Write-Host "📝 Fichiers trouvés: $($pythonFiles.Count)" -ForegroundColor Green
foreach ($file in $pythonFiles) {
    Write-Host "   - $file" -ForegroundColor Gray
}

$lintResults = @()
$totalIssues = 0

# 1. Black - Formatage du code
Write-Host ""
Write-Host "🎨 Vérification du formatage avec Black..." -ForegroundColor Cyan

$blackArgs = if ($Fix) { @("--line-length", "88") } else { @("--check", "--line-length", "88") }
$blackOutput = black @blackArgs $pythonFiles 2>&1
$blackExitCode = $LASTEXITCODE

if ($blackExitCode -eq 0) {
    Write-Host "✅ Black: Code correctement formaté" -ForegroundColor Green
} else {
    Write-Host "⚠️  Black: Problèmes de formatage détectés" -ForegroundColor Yellow
    if ($Fix) {
        Write-Host "🔧 Formatage automatique appliqué" -ForegroundColor Blue
    }
}

$lintResults += @{
    Tool = "Black"
    Status = if ($blackExitCode -eq 0) { "PASS" } else { "ISSUES" }
    Output = $blackOutput
}

# 2. isort - Tri des imports
Write-Host ""
Write-Host "📚 Vérification des imports avec isort..." -ForegroundColor Cyan

$isortArgs = if ($Fix) { @("--profile", "black") } else { @("--check-only", "--profile", "black") }
$isortOutput = isort @isortArgs $pythonFiles 2>&1
$isortExitCode = $LASTEXITCODE

if ($isortExitCode -eq 0) {
    Write-Host "✅ isort: Imports correctement triés" -ForegroundColor Green
} else {
    Write-Host "⚠️  isort: Problèmes d'imports détectés" -ForegroundColor Yellow
    if ($Fix) {
        Write-Host "🔧 Tri automatique appliqué" -ForegroundColor Blue
    }
}

$lintResults += @{
    Tool = "isort"
    Status = if ($isortExitCode -eq 0) { "PASS" } else { "ISSUES" }
    Output = $isortOutput
}

# 3. Flake8 - Analyse statique
Write-Host ""
Write-Host "🔍 Analyse statique avec Flake8..." -ForegroundColor Cyan

$flake8Config = @(
    "--max-line-length=88",
    "--extend-ignore=E203,W503",
    "--exclude=venv,build,dist,__pycache__"
)

$flake8Output = flake8 @flake8Config $pythonFiles 2>&1
$flake8ExitCode = $LASTEXITCODE

if ($flake8ExitCode -eq 0) {
    Write-Host "✅ Flake8: Aucun problème détecté" -ForegroundColor Green
} else {
    Write-Host "❌ Flake8: Problèmes détectés" -ForegroundColor Red
    $flake8Issues = ($flake8Output | Measure-Object).Count
    $totalIssues += $flake8Issues
    Write-Host "   Nombre d'issues: $flake8Issues" -ForegroundColor Red
}

$lintResults += @{
    Tool = "Flake8"
    Status = if ($flake8ExitCode -eq 0) { "PASS" } else { "FAIL" }
    Output = $flake8Output
    Issues = if ($flake8ExitCode -ne 0) { ($flake8Output | Measure-Object).Count } else { 0 }
}

# 4. MyPy - Vérification des types (si activé en mode strict)
if ($Strict) {
    Write-Host ""
    Write-Host "🔬 Vérification des types avec MyPy..." -ForegroundColor Cyan
    
    $mypyOutput = mypy --ignore-missing-imports $pythonFiles 2>&1
    $mypyExitCode = $LASTEXITCODE
    
    if ($mypyExitCode -eq 0) {
        Write-Host "✅ MyPy: Types corrects" -ForegroundColor Green
    } else {
        Write-Host "⚠️  MyPy: Problèmes de typage détectés" -ForegroundColor Yellow
        $mypyIssues = ($mypyOutput | Where-Object { $_ -match "error:" } | Measure-Object).Count
        $totalIssues += $mypyIssues
    }
    
    $lintResults += @{
        Tool = "MyPy"
        Status = if ($mypyExitCode -eq 0) { "PASS" } else { "ISSUES" }
        Output = $mypyOutput
        Issues = if ($mypyExitCode -ne 0) { ($mypyOutput | Where-Object { $_ -match "error:" } | Measure-Object).Count } else { 0 }
    }
}

# 5. Bandit - Analyse de sécurité
Write-Host ""
Write-Host "🔒 Analyse de sécurité avec Bandit..." -ForegroundColor Cyan

$banditOutput = bandit -r . -f json --exclude "./venv,./build,./dist" 2>$null
$banditExitCode = $LASTEXITCODE

if ($banditExitCode -eq 0) {
    Write-Host "✅ Bandit: Aucun problème de sécurité" -ForegroundColor Green
} else {
    Write-Host "⚠️  Bandit: Problèmes de sécurité potentiels détectés" -ForegroundColor Yellow
    try {
        $banditJson = $banditOutput | ConvertFrom-Json
        $securityIssues = $banditJson.results.Count
        $totalIssues += $securityIssues
        Write-Host "   Nombre d'issues de sécurité: $securityIssues" -ForegroundColor Yellow
    } catch {
        Write-Host "   Impossible de parser les résultats Bandit" -ForegroundColor Red
    }
}

$lintResults += @{
    Tool = "Bandit"
    Status = if ($banditExitCode -eq 0) { "PASS" } else { "ISSUES" }
    Output = $banditOutput
}

# Générer le rapport
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "📊 RAPPORT DE LINTING" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$reportContent = @"
# Rapport de Linting DNSchecker
Date: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")

## Résumé
- **Fichiers analysés**: $($pythonFiles.Count)
- **Total des issues**: $totalIssues
- **Mode de correction**: $(if ($Fix) { "Activé" } else { "Désactivé" })
- **Mode strict**: $(if ($Strict) { "Activé" } else { "Désactivé" })

## Résultats par outil
"@

foreach ($result in $lintResults) {
    $statusIcon = switch ($result.Status) {
        "PASS" { "✅" }
        "ISSUES" { "⚠️" }
        "FAIL" { "❌" }
    }
    
    Write-Host "🔧 $($result.Tool): $statusIcon $($result.Status)" -ForegroundColor $(
        switch ($result.Status) {
            "PASS" { "Green" }
            "ISSUES" { "Yellow" }
            "FAIL" { "Red" }
        }
    )
    
    if ($result.Issues -gt 0) {
        Write-Host "   Issues: $($result.Issues)" -ForegroundColor Red
    }
    
    $reportContent += @"

### $($result.Tool)
- **Statut**: $statusIcon $($result.Status)
$(if ($result.Issues) { "- **Issues**: $($result.Issues)" })

``````
$($result.Output -join "`n")
``````
"@
}

# Sauvegarder le rapport
$reportPath = "$reportsDir\lint_report_$(Get-Date -Format 'yyyyMMdd_HHmmss').md"
$reportContent | Out-File -FilePath $reportPath -Encoding UTF8

Write-Host ""
Write-Host "📋 Rapport sauvegardé: $reportPath" -ForegroundColor Blue

# Résultat final
Write-Host ""
if ($totalIssues -eq 0) {
    Write-Host "🎉 CODE PARFAITEMENT PROPRE!" -ForegroundColor Green
    exit 0
} else {
    Write-Host "⚠️  $totalIssues ISSUE(S) DÉTECTÉE(S)" -ForegroundColor Yellow
    if ($Fix) {
        Write-Host "🔧 Corrections automatiques appliquées quand possible" -ForegroundColor Blue
    } else {
        Write-Host "💡 Utilisez -Fix pour appliquer les corrections automatiques" -ForegroundColor Cyan
    }
    exit 1
}
