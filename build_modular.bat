@echo off
echo ========================================
echo Construction de DNSchecker (Version Modulaire)
echo ========================================

REM Activer l'environnement virtuel
call venv\Scripts\activate.bat

REM Nettoyer les anciens builds
if exist "build" rmdir /s /q "build"
if exist "dist\DNSchecker_Modular.exe" del "dist\DNSchecker_Modular.exe"

REM Construire l'exécutable
echo Construction en cours...
pyinstaller DNSchecker_modular.spec

REM Vérifier si la construction a réussi
if exist "dist\DNSchecker_Modular.exe" (
    echo.
    echo ========================================
    echo Construction terminée avec succès !
    echo Fichier généré: dist\DNSchecker_Modular.exe
    echo ========================================
    pause
) else (
    echo.
    echo ========================================
    echo ERREUR: La construction a échoué !
    echo ========================================
    pause
)
