# Script PowerShell pour construire toutes les versions
param(
    [switch]$Clean,
    [switch]$Verbose,
    [string]$Version = "auto"
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🏗️  Construction DNSchecker" -ForegroundColor Cyan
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

# Vérifier PyInstaller
$pyinstallerCheck = pip show pyinstaller 2>$null
if (-not $pyinstallerCheck) {
    Write-Host "📥 Installation de PyInstaller..." -ForegroundColor Yellow
    pip install pyinstaller
}

# Créer le répertoire de rapports s'il n'existe pas
$reportsDir = "reports"
if (-not (Test-Path $reportsDir)) {
    New-Item -ItemType Directory -Path $reportsDir | Out-Null
}

# Déterminer la version
if ($Version -eq "auto") {
    $Version = Get-Date -Format "v1.0.yyyyMMdd.HHmm"
}

Write-Host "🏷️  Version: $Version" -ForegroundColor Green

# Nettoyer si demandé
if ($Clean) {
    Write-Host ""
    Write-Host "🧹 Nettoyage des anciens builds..." -ForegroundColor Yellow
    
    $cleanDirs = @("build", "dist")
    foreach ($dir in $cleanDirs) {
        if (Test-Path $dir) {
            Remove-Item -Path $dir -Recurse -Force
            Write-Host "   Supprimé: $dir" -ForegroundColor Gray
        }
    }
    
    # Supprimer les anciens fichiers .spec temporaires
    Get-ChildItem -Path . -Name "*.spec" | Where-Object { $_ -like "*_temp*" } | ForEach-Object {
        Remove-Item -Path $_ -Force
        Write-Host "   Supprimé: $_" -ForegroundColor Gray
    }
}

$buildResults = @()
$buildStartTime = Get-Date

# 1. Construction version originale
Write-Host ""
Write-Host "🔨 Construction de la version originale..." -ForegroundColor Cyan

$originalBuildStart = Get-Date
$originalOutput = pyinstaller DNSchecker.spec --noconfirm 2>&1
$originalExitCode = $LASTEXITCODE
$originalBuildTime = (Get-Date) - $originalBuildStart

if ($originalExitCode -eq 0 -and (Test-Path "dist\DNSchecker.exe")) {
    $originalSize = (Get-Item "dist\DNSchecker.exe").Length
    Write-Host "✅ Version originale construite avec succès" -ForegroundColor Green
    Write-Host "   Taille: $([math]::Round($originalSize / 1MB, 2)) MB" -ForegroundColor Gray
    Write-Host "   Temps: $($originalBuildTime.TotalSeconds.ToString('F1'))s" -ForegroundColor Gray
} else {
    Write-Host "❌ Échec de la construction de la version originale" -ForegroundColor Red
    if ($Verbose) {
        Write-Host $originalOutput -ForegroundColor Red
    }
}

$buildResults += @{
    Version = "Originale"
    Success = ($originalExitCode -eq 0 -and (Test-Path "dist\DNSchecker.exe"))
    ExitCode = $originalExitCode
    BuildTime = $originalBuildTime
    Size = if (Test-Path "dist\DNSchecker.exe") { (Get-Item "dist\DNSchecker.exe").Length } else { 0 }
    Output = $originalOutput
}

# 2. Construction version modulaire
Write-Host ""
Write-Host "🔨 Construction de la version modulaire..." -ForegroundColor Cyan

$modularBuildStart = Get-Date
$modularOutput = pyinstaller DNSchecker_modular.spec --noconfirm 2>&1
$modularExitCode = $LASTEXITCODE
$modularBuildTime = (Get-Date) - $modularBuildStart

if ($modularExitCode -eq 0 -and (Test-Path "dist\DNSchecker_Modular.exe")) {
    $modularSize = (Get-Item "dist\DNSchecker_Modular.exe").Length
    Write-Host "✅ Version modulaire construite avec succès" -ForegroundColor Green
    Write-Host "   Taille: $([math]::Round($modularSize / 1MB, 2)) MB" -ForegroundColor Gray
    Write-Host "   Temps: $($modularBuildTime.TotalSeconds.ToString('F1'))s" -ForegroundColor Gray
} else {
    Write-Host "❌ Échec de la construction de la version modulaire" -ForegroundColor Red
    if ($Verbose) {
        Write-Host $modularOutput -ForegroundColor Red
    }
}

$buildResults += @{
    Version = "Modulaire"
    Success = ($modularExitCode -eq 0 -and (Test-Path "dist\DNSchecker_Modular.exe"))
    ExitCode = $modularExitCode
    BuildTime = $modularBuildTime
    Size = if (Test-Path "dist\DNSchecker_Modular.exe") { (Get-Item "dist\DNSchecker_Modular.exe").Length } else { 0 }
    Output = $modularOutput
}

# 3. Création d'une version portable (optionnel)
Write-Host ""
Write-Host "📦 Création du package portable..." -ForegroundColor Cyan

$portableDir = "dist\DNSchecker_Portable_$Version"
if (Test-Path $portableDir) {
    Remove-Item -Path $portableDir -Recurse -Force
}
New-Item -ItemType Directory -Path $portableDir | Out-Null

# Copier les exécutables
$successfulBuilds = $buildResults | Where-Object { $_.Success }
foreach ($build in $successfulBuilds) {
    $exeName = if ($build.Version -eq "Originale") { "DNSchecker.exe" } else { "DNSchecker_Modular.exe" }
    if (Test-Path "dist\$exeName") {
        Copy-Item -Path "dist\$exeName" -Destination "$portableDir\$exeName"
        Write-Host "   Copié: $exeName" -ForegroundColor Gray
    }
}

# Copier la documentation
$docFiles = @("README_MODULAR.md", "README_EXE.md", "requirements.txt")
foreach ($docFile in $docFiles) {
    if (Test-Path $docFile) {
        Copy-Item -Path $docFile -Destination "$portableDir\$docFile"
        Write-Host "   Copié: $docFile" -ForegroundColor Gray
    }
}

# Créer un fichier de version
$versionInfo = @"
DNSchecker - Version $Version
Date de construction: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")

Versions incluses:
$(foreach ($build in $buildResults) {
    $status = if ($build.Success) { "✅ Succès" } else { "❌ Échec" }
    "- $($build.Version): $status"
})

Tailles des fichiers:
$(foreach ($build in $buildResults | Where-Object { $_.Success }) {
    $sizeMB = [math]::Round($build.Size / 1MB, 2)
    "- $($build.Version): $sizeMB MB"
})
"@

$versionInfo | Out-File -FilePath "$portableDir\VERSION.txt" -Encoding UTF8

# Créer un ZIP du package portable
if (Get-Command Compress-Archive -ErrorAction SilentlyContinue) {
    $zipPath = "dist\DNSchecker_Portable_$Version.zip"
    Compress-Archive -Path "$portableDir\*" -DestinationPath $zipPath -Force
    Write-Host "📦 Package portable créé: $zipPath" -ForegroundColor Green
}

$totalBuildTime = (Get-Date) - $buildStartTime

# Générer le rapport de construction
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "📊 RAPPORT DE CONSTRUCTION" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$reportContent = @"
# Rapport de Construction DNSchecker
Date: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
Version: $Version

## Résumé
- **Temps total**: $($totalBuildTime.TotalMinutes.ToString('F1')) minutes
- **Builds réussis**: $($buildResults | Where-Object { $_.Success } | Measure-Object).Count / $($buildResults.Count)

## Détails par version
"@

foreach ($result in $buildResults) {
    $statusIcon = if ($result.Success) { "✅" } else { "❌" }
    $status = if ($result.Success) { "SUCCÈS" } else { "ÉCHEC" }
    $sizeMB = if ($result.Size -gt 0) { [math]::Round($result.Size / 1MB, 2) } else { 0 }
    
    Write-Host "🏗️  $($result.Version): $statusIcon $status" -ForegroundColor $(if ($result.Success) { "Green" } else { "Red" })
    if ($result.Success) {
        Write-Host "   Taille: $sizeMB MB" -ForegroundColor Gray
        Write-Host "   Temps: $($result.BuildTime.TotalSeconds.ToString('F1'))s" -ForegroundColor Gray
    }
    
    $reportContent += @"

### $($result.Version)
- **Statut**: $statusIcon $status
- **Temps de construction**: $($result.BuildTime.TotalSeconds.ToString('F1'))s
$(if ($result.Success) { "- **Taille**: $sizeMB MB" })
$(if (-not $result.Success) { "- **Code de sortie**: $($result.ExitCode)" })

``````
$($result.Output -join "`n")
``````
"@
}

# Sauvegarder le rapport
$reportPath = "$reportsDir\build_report_$(Get-Date -Format 'yyyyMMdd_HHmmss').md"
$reportContent | Out-File -FilePath $reportPath -Encoding UTF8

Write-Host ""
Write-Host "📋 Rapport sauvegardé: $reportPath" -ForegroundColor Blue

# Résultat final
$successCount = ($buildResults | Where-Object { $_.Success } | Measure-Object).Count
Write-Host ""
if ($successCount -eq $buildResults.Count) {
    Write-Host "🎉 TOUTES LES CONSTRUCTIONS ONT RÉUSSI!" -ForegroundColor Green
    Write-Host "📦 Package portable disponible dans dist/" -ForegroundColor Cyan
    exit 0
} else {
    Write-Host "⚠️  $($buildResults.Count - $successCount) CONSTRUCTION(S) ONT ÉCHOUÉ" -ForegroundColor Yellow
    exit 1
}
