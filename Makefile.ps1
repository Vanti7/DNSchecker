# Makefile PowerShell pour DNSchecker
# Usage: .\Makefile.ps1 <command> [options]

param(
    [Parameter(Position=0)]
    [string]$Command = "help",
    
    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]$Args
)

# Couleurs pour l'affichage
function Write-Title($text) { Write-Host $text -ForegroundColor Magenta }
function Write-Success($text) { Write-Host $text -ForegroundColor Green }
function Write-Warning($text) { Write-Host $text -ForegroundColor Yellow }
function Write-Error($text) { Write-Host $text -ForegroundColor Red }
function Write-Info($text) { Write-Host $text -ForegroundColor Cyan }

# Commandes disponibles
$commands = @{
    "help" = @{
        Description = "Affiche cette aide"
        Script = { Show-Help }
    }
    "setup" = @{
        Description = "Configure l'environnement de développement"
        Script = { & "scripts\setup_dev.ps1" @Args }
    }
    "test" = @{
        Description = "Exécute les tests unitaires"
        Script = { & "scripts\run_tests.ps1" @Args }
    }
    "lint" = @{
        Description = "Analyse le code (linting)"
        Script = { & "scripts\run_linting.ps1" @Args }
    }
    "build" = @{
        Description = "Construit les exécutables"
        Script = { & "scripts\build_all.ps1" @Args }
    }
    "pipeline" = @{
        Description = "Exécute le pipeline CI/CD complet"
        Script = { & "scripts\ci_cd_pipeline.ps1" @Args }
    }
    "clean" = @{
        Description = "Nettoie les fichiers temporaires"
        Script = { Invoke-Clean }
    }
    "dev" = @{
        Description = "Lance l'application en mode développement"
        Script = { Invoke-Dev }
    }
    "format" = @{
        Description = "Formate automatiquement le code"
        Script = { & "scripts\run_linting.ps1" -Fix @Args }
    }
    "check" = @{
        Description = "Vérification rapide (tests + lint)"
        Script = { Invoke-QuickCheck }
    }
    "release" = @{
        Description = "Prépare une release complète"
        Script = { Invoke-Release }
    }
    "version" = @{
        Description = "Gestion des versions (info, bump)"
        Script = { & "scripts\version.ps1" @Args }
    }
    "bump" = @{
        Description = "Bump automatique de version"
        Script = { & "scripts\version.ps1" -Bump @Args }
    }
}

function Show-Help {
    Write-Title "Makefile PowerShell - DNSchecker"
    Write-Host ""
    Write-Info "Usage: .\Makefile.ps1 <command> [options]"
    Write-Host ""
    Write-Info "Commandes disponibles:"
    
    foreach ($cmd in $commands.GetEnumerator() | Sort-Object Key) {
        $padding = " " * (12 - $cmd.Key.Length)
        Write-Host "  $($cmd.Key)$padding - $($cmd.Value.Description)" -ForegroundColor Gray
    }
    
    Write-Host ""
    Write-Info "Exemples:"
    Write-Host "  .\Makefile.ps1 setup           # Configuration initiale" -ForegroundColor Gray
    Write-Host "  .\Makefile.ps1 test -Verbose   # Tests avec sortie détaillée" -ForegroundColor Gray
    Write-Host "  .\Makefile.ps1 lint -Fix       # Correction automatique du code" -ForegroundColor Gray
    Write-Host "  .\Makefile.ps1 build -Clean    # Construction propre" -ForegroundColor Gray
    Write-Host "  .\Makefile.ps1 pipeline        # Pipeline CI/CD complet" -ForegroundColor Gray
}

function Invoke-Clean {
    Write-Title "Nettoyage des fichiers temporaires"
    
    $cleanTargets = @(
        @{ Path = "build"; Description = "Répertoire de build PyInstaller" },
        @{ Path = "dist"; Description = "Répertoire de distribution" },
        @{ Path = "__pycache__"; Description = "Cache Python (racine)" },
        @{ Path = "*.pyc"; Description = "Fichiers bytecode Python" },
        @{ Path = "*.pyo"; Description = "Fichiers bytecode optimisés" },
        @{ Path = "*.spec.bak"; Description = "Sauvegardes de fichiers spec" },
        @{ Path = "reports\*"; Description = "Anciens rapports" },
        @{ Path = "logs\*.log"; Description = "Fichiers de log" }
    )
    
    foreach ($target in $cleanTargets) {
        if (Test-Path $target.Path) {
            try {
                Remove-Item -Path $target.Path -Recurse -Force -ErrorAction Stop
                Write-Success "Supprimé: $($target.Description)"
            } catch {
                Write-Warning "Impossible de supprimer: $($target.Path)"
            }
        } else {
            Write-Info "Déjà propre: $($target.Description)"
        }
    }
    
    # Nettoyer les __pycache__ dans tous les sous-répertoires
    Get-ChildItem -Path . -Name "__pycache__" -Recurse -Directory | ForEach-Object {
        $fullPath = $_.FullName
        if ($fullPath -notlike "*venv*") {
            Remove-Item -Path $fullPath -Recurse -Force
            Write-Success "Supprimé: $fullPath"
        }
    }
    
    Write-Success "Nettoyage terminé!"
}

function Invoke-Dev {
    Write-Title "Lancement en mode développement"
    
    # Vérifier l'environnement virtuel
    $venvPath = "venv\Scripts\Activate.ps1"
    if (-not (Test-Path $venvPath)) {
        Write-Error "Environnement virtuel non trouvé. Exécutez d'abord: .\Makefile.ps1 setup"
        return 1
    }
    
    # Activer l'environnement virtuel
    Write-Info "Activation de l'environnement virtuel..."
    & $venvPath
    
    # Lancer l'application
    Write-Info "Lancement de DNSchecker..."
    python main.py
}

function Invoke-QuickCheck {
    Write-Title "Vérification rapide"
    
    Write-Info "Exécution des tests..."
    & "scripts\run_tests.ps1"
    $testResult = $LASTEXITCODE
    
    if ($testResult -eq 0) {
        Write-Success "Tests réussis"
        
        Write-Info "Analyse du code..."
        & "scripts\run_linting.ps1"
        $lintResult = $LASTEXITCODE
        
        if ($lintResult -eq 0) {
            Write-Success "Vérification rapide réussie!"
            return 0
        } else {
            Write-Warning "Problèmes de code détectés"
            return 1
        }
    } else {
        Write-Error "Tests échoués"
        return 1
    }
}

function Invoke-Release {
    Write-Title "Préparation de la release"
    
    Write-Info "Vérification complète avant release..."
    
    # Pipeline complet
    & "scripts\ci_cd_pipeline.ps1" -Clean -Strict
    $pipelineResult = $LASTEXITCODE
    
    if ($pipelineResult -eq 0) {
        Write-Success "Pipeline réussi"
        
        # Créer un tag de version
        $version = "v1.0.$(Get-Date -Format 'yyyyMMdd.HHmm')"
        Write-Info "Version suggérée: $version"
        
        # Vérifier si Git est disponible
        if (Get-Command git -ErrorAction SilentlyContinue) {
            $createTag = Read-Host "Créer un tag Git? (y/N)"
            if ($createTag -eq "y" -or $createTag -eq "Y") {
                git tag -a $version -m "Release $version"
                Write-Success "Tag $version créé"
            }
        }
        
        Write-Success "Release prête!"
        Write-Info "Fichiers disponibles dans dist/"
        
        if (Test-Path "dist") {
            Get-ChildItem -Path "dist" -File | ForEach-Object {
                $sizeMB = [math]::Round($_.Length / 1MB, 2)
                Write-Host "   $($_.Name) ($sizeMB MB)" -ForegroundColor Gray
            }
        }
        
    } else {
        Write-Error "Pipeline échoué - Release annulée"
        return 1
    }
}

# Exécution de la commande
if ($commands.ContainsKey($Command)) {
    try {
        & $commands[$Command].Script
        exit $LASTEXITCODE
    } catch {
        Write-Error "Erreur lors de l'exécution de '$Command': $($_.Exception.Message)"
        exit 1
    }
} else {
    Write-Error "Commande inconnue: '$Command'"
    Write-Host ""
    Show-Help
    exit 1
}
