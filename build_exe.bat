@echo off
echo ========================================
echo    Construction de DNSchecker.exe
echo ========================================
echo.

REM Activer l'environnement virtuel
call venv\Scripts\activate.bat

REM Nettoyer les anciens builds
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "__pycache__" rmdir /s /q "__pycache__"

echo Nettoyage des anciens builds termine.
echo.

REM Construire l'executable
echo Construction de l'executable en cours...
pyinstaller --clean DNSchecker_new.spec

REM Verifier si la construction a reussi
if exist "dist\DNSchecker.exe" (
    echo.
    echo ========================================
    echo    CONSTRUCTION REUSSIE !
    echo ========================================
    echo.
    echo L'executable a ete cree dans: dist\DNSchecker.exe
    echo Taille du fichier:
    dir "dist\DNSchecker.exe" | find "DNSchecker.exe"
    echo.
    echo Voulez-vous tester l'executable maintenant ? (O/N)
    set /p choice=
    if /i "%choice%"=="O" (
        echo Lancement de DNSchecker.exe...
        start "" "dist\DNSchecker.exe"
    )
) else (
    echo.
    echo ========================================
    echo    ERREUR DE CONSTRUCTION !
    echo ========================================
    echo.
    echo L'executable n'a pas pu etre cree.
    echo Verifiez les messages d'erreur ci-dessus.
)

echo.
pause
