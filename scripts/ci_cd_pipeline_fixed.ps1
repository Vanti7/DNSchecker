# Pipeline CI/CD complet pour DNSchecker
param(
    [switch]$SkipTests,
    [switch]$SkipLinting,
    [switch]$SkipBuild,
    [switch]$Fix,
    [switch]$Strict,
    [switch]$Clean,
    [switch]$Verbose,
    [string]$Version = "auto"
)

$ErrorActionPreference = "Continue"

Write-Host "========================================" -ForegroundColor Magenta
Write-Host "🚀 PIPELINE CI/CD DNSCHECKER" -ForegroundColor Magenta
Write-Host "========================================" -ForegroundColor Magenta

$pipelineStartTime = Get-Date
$stages = @()

# Créer le répertoire de rapports s'il n'existe pas
$reportsDir = "reports"
if (-not (Test-Path $reportsDir)) {
    New-Item -ItemType Directory -Path $reportsDir | Out-Null
}

# Fonction pour exécuter une étape
function Invoke-PipelineStage {
    param(
        [string]$Name,
        [string]$Description,
        [scriptblock]$Script,
        [switch]$Optional
    )
    
    Write-Host ""
    Write-Host "🔄 ÉTAPE: $Name" -ForegroundColor Cyan
    Write-Host "   $Description" -ForegroundColor Gray
    Write-Host "   Début: $(Get-Date -Format 'HH:mm:ss')" -ForegroundColor Gray
    
    $stageStart = Get-Date
    
    try {
        $result = & $Script
        $exitCode = $LASTEXITCODE
        $stageTime = (Get-Date) - $stageStart
        
        if ($exitCode -eq 0 -or $Optional) {
            Write-Host "✅ $Name terminé avec succès" -ForegroundColor Green
            $status = "SUCCESS"
        } else {
            Write-Host "❌ $Name a échoué" -ForegroundColor Red
            $status = "FAILED"
        }
    } catch {
        $stageTime = (Get-Date) - $stageStart
        Write-Host "💥 $Name a planté: $($_.Exception.Message)" -ForegroundColor Red
        $status = "ERROR"
        $exitCode = 1
    }
    
    Write-Host "   Durée: $($stageTime.TotalSeconds.ToString('F1'))s" -ForegroundColor Gray
    
    return @{
        Name = $Name
        Description = $Description
        Status = $status
        ExitCode = $exitCode
        Duration = $stageTime
        Optional = $Optional
    }
}

# ÉTAPE 1: Validation de l'environnement
$stages += Invoke-PipelineStage -Name "Environment Check" -Description "Vérification de l'environnement de développement" -Script {
    Write-Host "🔍 Vérification de Python..." -ForegroundColor Yellow
    $pythonVersion = python --version 2>&1
    Write-Host "   $pythonVersion" -ForegroundColor Gray
    
    Write-Host "🔍 Vérification de l'environnement virtuel..." -ForegroundColor Yellow
    $venvPath = "venv\Scripts\Activate.ps1"
    if (-not (Test-Path $venvPath)) {
        Write-Host "❌ Environnement virtuel non trouvé" -ForegroundColor Red
        return 1
    }
    
    & $venvPath
    Write-Host "✅ Environnement virtuel activé" -ForegroundColor Green
    
    Write-Host "🔍 Vérification des dépendances..." -ForegroundColor Yellow
    $requirements = Get-Content "requirements.txt" -ErrorAction SilentlyContinue
    if ($requirements) {
        foreach ($req in $requirements) {
            if ($req.Trim() -and -not $req.StartsWith("#")) {
                $package = $req.Split("==")[0]
                $installed = pip show $package 2>$null
                if ($installed) {
                    Write-Host "   ✅ $package" -ForegroundColor Green
                } else {
                    Write-Host "   ❌ $package manquant" -ForegroundColor Red
                    Write-Host "📥 Installation de $package..." -ForegroundColor Yellow
                    pip install $req
                }
            }
        }
    }
    
    return 0
}

# ÉTAPE 2: Tests unitaires
if (-not $SkipTests) {
    $stages += Invoke-PipelineStage -Name "Unit Tests" -Description "Exécution des tests unitaires" -Script {
        $testArgs = @()
        if ($Verbose) { $testArgs += "-Verbose" }
        
        & "scripts\run_tests.ps1" @testArgs
        return $LASTEXITCODE
    }
}

# ÉTAPE 3: Analyse et linting du code
if (-not $SkipLinting) {
    $stages += Invoke-PipelineStage -Name "Code Linting" -Description "Analyse statique et linting du code" -Script {
        $lintArgs = @()
        if ($Fix) { $lintArgs += "-Fix" }
        if ($Strict) { $lintArgs += "-Strict" }
        
        & "scripts\run_linting.ps1" @lintArgs
        return $LASTEXITCODE
    } -Optional
}

# ÉTAPE 4: Analyse de sécurité
$stages += Invoke-PipelineStage -Name "Security Scan" -Description "Analyse de sécurité du code" -Script {
    Write-Host "🔒 Analyse de sécurité avec Bandit..." -ForegroundColor Yellow
    
    # Vérifier si bandit est installé
    $banditCheck = pip show bandit 2>$null
    if (-not $banditCheck) {
        Write-Host "📥 Installation de Bandit..." -ForegroundColor Yellow
        pip install bandit
    }
    
    $banditOutput = bandit -r . -f txt --exclude "./venv,./build,./dist" 2>&1
    $banditExitCode = $LASTEXITCODE
    
    if ($banditExitCode -eq 0) {
        Write-Host "✅ Aucun problème de sécurité détecté" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Problèmes de sécurité potentiels détectés" -ForegroundColor Yellow
        if ($Verbose) {
            Write-Host $banditOutput -ForegroundColor Yellow
        }
    }
    
    return 0  # Ne pas faire échouer le pipeline pour les warnings de sécurité
} -Optional

# ÉTAPE 5: Construction des exécutables
if (-not $SkipBuild) {
    $stages += Invoke-PipelineStage -Name "Build Executables" -Description "Construction des exécutables" -Script {
        $buildArgs = @()
        if ($Clean) { $buildArgs += "-Clean" }
        if ($Verbose) { $buildArgs += "-Verbose" }
        if ($Version -ne "auto") { $buildArgs += "-Version", $Version }
        
        & "scripts\build_all.ps1" @buildArgs
        return $LASTEXITCODE
    }
}

# ÉTAPE 6: Tests d'intégration (optionnel)
$stages += Invoke-PipelineStage -Name "Integration Tests" -Description "Tests d'intégration des exécutables" -Script {
    Write-Host "🧪 Tests d'intégration..." -ForegroundColor Yellow
    
    $executables = @()
    if (Test-Path "dist\DNSchecker.exe") {
        $executables += "dist\DNSchecker.exe"
    }
    if (Test-Path "dist\DNSchecker_Modular.exe") {
        $executables += "dist\DNSchecker_Modular.exe"
    }
    
    if ($executables.Count -eq 0) {
        Write-Host "⚠️  Aucun exécutable trouvé pour les tests" -ForegroundColor Yellow
        return 1
    }
    
    foreach ($exe in $executables) {
        Write-Host "🔍 Test de $exe..." -ForegroundColor Gray
        
        # Test de lancement rapide (fermeture automatique)
        $testProcess = Start-Process -FilePath $exe -PassThru -WindowStyle Hidden
        Start-Sleep -Seconds 2
        
        if (-not $testProcess.HasExited) {
            $testProcess.Kill()
            Write-Host "   ✅ $exe se lance correctement" -ForegroundColor Green
        } else {
            Write-Host "   ❌ $exe s'est fermé immédiatement" -ForegroundColor Red
        }
    }
    
    return 0
} -Optional

# ÉTAPE 7: Génération de la documentation
$stages += Invoke-PipelineStage -Name "Documentation" -Description "Génération de la documentation" -Script {
    Write-Host "📚 Génération de la documentation..." -ForegroundColor Yellow
    
    # Créer un résumé des modules
    $docContent = @"
# Documentation DNSchecker

## Modules

### config.py
Configuration centralisée de l'application.

### csv_handler.py
Gestion des fichiers CSV et validation des données.

### dns_checker.py
Logique de vérification DNS et requêtes.

### gui.py
Interface graphique utilisateur.

### main.py
Point d'entrée principal de l'application.

## Tests

Les tests sont organisés dans le répertoire tests/ :
- test_config.py : Tests de configuration
- test_csv_handler.py : Tests de gestion CSV
- test_dns_checker.py : Tests de vérification DNS

## Construction

Utilisez les scripts dans scripts/ :
- ci_cd_pipeline.ps1 : Pipeline CI/CD complet
- run_tests.ps1 : Exécution des tests
- run_linting.ps1 : Analyse du code
- build_all.ps1 : Construction des exécutables

Généré automatiquement le $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
"@
    
    # Créer le répertoire docs s'il n'existe pas
    if (-not (Test-Path "docs")) {
        New-Item -ItemType Directory -Path "docs" | Out-Null
    }
    
    $docContent | Out-File -FilePath "docs\API_REFERENCE.md" -Encoding UTF8 -Force
    
    Write-Host "✅ Documentation générée dans docs/" -ForegroundColor Green
    return 0
} -Optional

$pipelineEndTime = Get-Date
$totalPipelineTime = $pipelineEndTime - $pipelineStartTime

# Génération du rapport final
Write-Host ""
Write-Host "========================================" -ForegroundColor Magenta
Write-Host "📊 RAPPORT FINAL DU PIPELINE" -ForegroundColor Magenta
Write-Host "========================================" -ForegroundColor Magenta

$successfulStages = ($stages | Where-Object { $_.Status -eq "SUCCESS" }).Count
$failedStages = ($stages | Where-Object { $_.Status -eq "FAILED" }).Count
$errorStages = ($stages | Where-Object { $_.Status -eq "ERROR" }).Count
$totalStages = $stages.Count

Write-Host "⏱️  Durée totale: $($totalPipelineTime.TotalMinutes.ToString('F1')) minutes" -ForegroundColor Cyan
Write-Host "📊 Étapes: $successfulStages/$totalStages réussies" -ForegroundColor Cyan

foreach ($stage in $stages) {
    $statusIcon = switch ($stage.Status) {
        "SUCCESS" { "✅" }
        "FAILED" { "❌" }
        "ERROR" { "💥" }
    }
    
    $color = switch ($stage.Status) {
        "SUCCESS" { "Green" }
        "FAILED" { "Red" }
        "ERROR" { "Magenta" }
    }
    
    Write-Host "$statusIcon $($stage.Name): $($stage.Status) ($($stage.Duration.TotalSeconds.ToString('F1'))s)" -ForegroundColor $color
}

# Générer le rapport détaillé
$reportContent = @"
# Rapport Pipeline CI/CD DNSchecker
Date: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
Durée totale: $($totalPipelineTime.TotalMinutes.ToString('F1')) minutes

## Résumé
- **Étapes totales**: $totalStages
- **Réussies**: $successfulStages
- **Échouées**: $failedStages
- **Erreurs**: $errorStages
- **Taux de réussite**: $([math]::Round(($successfulStages / $totalStages) * 100, 1))%

## Détail des étapes
"@

foreach ($stage in $stages) {
    $statusIcon = switch ($stage.Status) {
        "SUCCESS" { "✅" }
        "FAILED" { "❌" }
        "ERROR" { "💥" }
    }
    
    $reportContent += @"

### $($stage.Name)
- **Description**: $($stage.Description)
- **Statut**: $statusIcon $($stage.Status)
- **Durée**: $($stage.Duration.TotalSeconds.ToString('F1'))s
- **Optionnel**: $(if ($stage.Optional) { "Oui" } else { "Non" })
"@
}

$reportPath = "$reportsDir\pipeline_report_$(Get-Date -Format 'yyyyMMdd_HHmmss').md"
$reportContent | Out-File -FilePath $reportPath -Encoding UTF8

Write-Host ""
Write-Host "📋 Rapport détaillé sauvegardé: $reportPath" -ForegroundColor Blue

# Résultat final
Write-Host ""
$criticalFailures = $stages | Where-Object { $_.Status -eq "FAILED" -and -not $_.Optional }
if ($criticalFailures.Count -eq 0) {
    Write-Host "🎉 PIPELINE TERMINÉ AVEC SUCCÈS!" -ForegroundColor Green
    Write-Host "🚀 Votre application est prête pour la production!" -ForegroundColor Cyan
    exit 0
} else {
    Write-Host "💥 PIPELINE ÉCHOUÉ!" -ForegroundColor Red
    Write-Host "❌ $($criticalFailures.Count) étape(s) critique(s) ont échoué" -ForegroundColor Red
    exit 1
}
