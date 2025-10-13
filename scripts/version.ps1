# Script PowerShell pour la gestion des versions sémantiques
param(
    [switch]$Bump,
    [switch]$Info,
    [switch]$NoTag,
    [string]$Type = "auto"  # auto, major, minor, patch
)

Write-Host "========================================" -ForegroundColor Magenta
Write-Host "🏷️  Gestionnaire de Versions DNSchecker" -ForegroundColor Magenta
Write-Host "========================================" -ForegroundColor Magenta

# Activer l'environnement virtuel si disponible
$venvPath = "venv\Scripts\Activate.ps1"
if (Test-Path $venvPath) {
    & $venvPath
}

if ($Info) {
    Write-Host "📊 Informations de version actuelles:" -ForegroundColor Cyan
    python scripts\version_manager.py --info
    
    # Afficher aussi les commits récents
    Write-Host ""
    Write-Host "📝 Commits récents:" -ForegroundColor Cyan
    try {
        $commits = git log --oneline -10
        foreach ($commit in $commits) {
            Write-Host "   $commit" -ForegroundColor Gray
        }
    } catch {
        Write-Host "   Impossible de récupérer les commits Git" -ForegroundColor Yellow
    }
    
} elseif ($Bump) {
    Write-Host "🚀 Bump de version automatique..." -ForegroundColor Green
    
    # Vérifier que nous sommes dans un repo Git
    if (-not (Test-Path ".git")) {
        Write-Host "❌ Pas de repository Git trouvé" -ForegroundColor Red
        exit 1
    }
    
    # Vérifier s'il y a des changements non committés
    $gitStatus = git status --porcelain
    if ($gitStatus) {
        Write-Host "⚠️  Changements non committés détectés:" -ForegroundColor Yellow
        foreach ($change in $gitStatus) {
            Write-Host "   $change" -ForegroundColor Gray
        }
        
        $continue = Read-Host "Continuer quand même? (y/N)"
        if ($continue -ne "y" -and $continue -ne "Y") {
            Write-Host "❌ Bump annulé" -ForegroundColor Red
            exit 1
        }
    }
    
    # Analyser les commits pour déterminer le type de bump
    Write-Host "🔍 Analyse des commits..." -ForegroundColor Yellow
    
    $args = @("--bump")
    if ($NoTag) {
        $args += "--no-tag"
    }
    
    $newVersion = python scripts\version_manager.py @args
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ $newVersion" -ForegroundColor Green
        
        # Afficher les informations de la nouvelle version
        Write-Host ""
        Write-Host "📋 Détails de la nouvelle version:" -ForegroundColor Cyan
        python scripts\version_manager.py --info
        
        # Proposer de pousser les changements
        if (-not $NoTag) {
            Write-Host ""
            $pushTags = Read-Host "Pousser les tags vers le repository distant? (y/N)"
            if ($pushTags -eq "y" -or $pushTags -eq "Y") {
                Write-Host "📤 Push des tags..." -ForegroundColor Blue
                git push --tags
                if ($LASTEXITCODE -eq 0) {
                    Write-Host "✅ Tags poussés avec succès" -ForegroundColor Green
                } else {
                    Write-Host "❌ Erreur lors du push des tags" -ForegroundColor Red
                }
            }
        }
        
    } else {
        Write-Host "❌ Erreur lors du bump de version" -ForegroundColor Red
        exit 1
    }
    
} else {
    Write-Host "Usage:" -ForegroundColor Cyan
    Write-Host "  .\scripts\version.ps1 -Info     # Afficher les informations de version" -ForegroundColor Gray
    Write-Host "  .\scripts\version.ps1 -Bump     # Bump automatique de version" -ForegroundColor Gray
    Write-Host "  .\scripts\version.ps1 -Bump -NoTag  # Bump sans créer de tag" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Commits conventionnels supportés:" -ForegroundColor Cyan
    Write-Host "  feat: nouvelle fonctionnalité (MINOR)" -ForegroundColor Gray
    Write-Host "  fix: correction de bug (PATCH)" -ForegroundColor Gray
    Write-Host "  BREAKING CHANGE: changement incompatible (MAJOR)" -ForegroundColor Gray
    Write-Host "  feat!: ou fix!: changement incompatible (MAJOR)" -ForegroundColor Gray
}
