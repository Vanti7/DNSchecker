# Script PowerShell pour exécuter les tests
param(
    [switch]$Verbose,
    [switch]$Coverage,
    [string]$TestPattern = "test_*.py"
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🧪 Exécution des Tests DNSchecker" -ForegroundColor Cyan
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

# Installer les dépendances de test si nécessaire
$testRequirements = @("pytest", "pytest-cov", "coverage")
foreach ($package in $testRequirements) {
    Write-Host "📋 Vérification de $package..." -ForegroundColor Gray
    $installed = pip show $package 2>$null
    if (-not $installed) {
        Write-Host "📥 Installation de $package..." -ForegroundColor Yellow
        pip install $package
    }
}

# Créer le répertoire de rapports s'il n'existe pas
$reportsDir = "reports"
if (-not (Test-Path $reportsDir)) {
    New-Item -ItemType Directory -Path $reportsDir | Out-Null
}

Write-Host ""
Write-Host "🔍 Recherche des tests..." -ForegroundColor Green

# Exécuter les tests avec unittest
$testFiles = Get-ChildItem -Path "tests" -Name $TestPattern
if ($testFiles.Count -eq 0) {
    Write-Host "❌ Aucun fichier de test trouvé" -ForegroundColor Red
    exit 1
}

Write-Host "📝 Tests trouvés: $($testFiles.Count)" -ForegroundColor Green
foreach ($file in $testFiles) {
    Write-Host "   - $file" -ForegroundColor Gray
}

Write-Host ""
Write-Host "🚀 Lancement des tests..." -ForegroundColor Green

# Exécuter les tests
$testResults = @()
$totalTests = 0
$passedTests = 0
$failedTests = 0

foreach ($testFile in $testFiles) {
    $testPath = "tests\$testFile"
    Write-Host ""
    Write-Host "▶️  Exécution de $testFile..." -ForegroundColor Cyan
    
    $output = python -m unittest $testPath.Replace('\', '.').Replace('.py', '') 2>&1
    $exitCode = $LASTEXITCODE
    
    if ($Verbose) {
        Write-Host $output -ForegroundColor Gray
    }
    
    # Analyser les résultats
    $testCount = 0
    $errors = 0
    $failures = 0
    
    foreach ($line in $output) {
        if ($line -match "Ran (\d+) test") {
            $testCount = [int]$matches[1]
        }
        if ($line -match "FAILED \(.*errors=(\d+)") {
            $errors = [int]$matches[1]
        }
        if ($line -match "FAILED \(.*failures=(\d+)") {
            $failures = [int]$matches[1]
        }
    }
    
    $totalTests += $testCount
    
    if ($exitCode -eq 0) {
        $passedTests += $testCount
        Write-Host "✅ $testFile: $testCount tests passés" -ForegroundColor Green
    } else {
        $failedTests += ($errors + $failures)
        $passedTests += ($testCount - $errors - $failures)
        Write-Host "❌ $testFile: $($errors + $failures) échecs sur $testCount tests" -ForegroundColor Red
    }
    
    $testResults += @{
        File = $testFile
        Total = $testCount
        Passed = if ($exitCode -eq 0) { $testCount } else { $testCount - $errors - $failures }
        Failed = $errors + $failures
        ExitCode = $exitCode
    }
}

# Générer le rapport
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "📊 RAPPORT DE TESTS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$reportContent = @"
# Rapport de Tests DNSchecker
Date: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")

## Résumé
- **Total des tests**: $totalTests
- **Tests réussis**: $passedTests
- **Tests échoués**: $failedTests
- **Taux de réussite**: $([math]::Round(($passedTests / $totalTests) * 100, 2))%

## Détails par fichier
"@

foreach ($result in $testResults) {
    $status = if ($result.ExitCode -eq 0) { "✅ PASS" } else { "❌ FAIL" }
    $percentage = if ($result.Total -gt 0) { [math]::Round(($result.Passed / $result.Total) * 100, 2) } else { 0 }
    
    Write-Host "📄 $($result.File): $($result.Passed)/$($result.Total) ($percentage%) $status" -ForegroundColor $(if ($result.ExitCode -eq 0) { "Green" } else { "Red" })
    
    $reportContent += @"

### $($result.File)
- Tests: $($result.Total)
- Réussis: $($result.Passed)
- Échoués: $($result.Failed)
- Statut: $status
- Pourcentage: $percentage%
"@
}

# Sauvegarder le rapport
$reportPath = "$reportsDir\test_report_$(Get-Date -Format 'yyyyMMdd_HHmmss').md"
$reportContent | Out-File -FilePath $reportPath -Encoding UTF8

Write-Host ""
Write-Host "📋 Rapport sauvegardé: $reportPath" -ForegroundColor Blue

# Résultat final
Write-Host ""
if ($failedTests -eq 0) {
    Write-Host "🎉 TOUS LES TESTS SONT PASSÉS!" -ForegroundColor Green
    exit 0
} else {
    Write-Host "💥 $failedTests TEST(S) ONT ÉCHOUÉ" -ForegroundColor Red
    exit 1
}
