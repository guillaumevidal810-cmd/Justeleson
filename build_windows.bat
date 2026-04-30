@echo off
echo.
echo ======================================================
echo   Construction de "Juste le son" - Windows
echo ======================================================
echo.

REM -- Verifier Python --
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR : Python est introuvable.
    echo Telechargez-le sur https://python.org
    echo Cochez "Add Python to PATH" lors de l'installation.
    echo.
    pause
    exit /b 1
)
echo [1/4] Python detecte.

REM -- Installer les dependances --
echo [2/4] Installation des dependances...
pip install --quiet customtkinter pyinstaller
if errorlevel 1 (
    echo ERREUR lors de l'installation des dependances.
    pause
    exit /b 1
)
echo       OK.

REM -- Verifier ffmpeg.exe --
echo [3/4] Verification de ffmpeg.exe...
if not exist "ffmpeg.exe" (
    echo.
    echo ATTENTION : ffmpeg.exe est introuvable dans ce dossier.
    echo.
    echo Suivez ces etapes :
    echo   1. Allez sur : https://www.gyan.dev/ffmpeg/builds/
    echo   2. Telechargez "ffmpeg-release-essentials.zip"
    echo   3. Ouvrez l'archive, entrez dans le dossier bin\
    echo   4. Copiez "ffmpeg.exe" dans ce dossier
    echo   5. Relancez ce script
    echo.
    pause
    exit /b 1
)
echo       ffmpeg.exe trouve.

REM -- Construire l'executable --
echo [4/4] Construction de l'executable...
echo.

pyinstaller --onefile --windowed --name "Juste le son" --add-binary "ffmpeg.exe;." juste_le_son.py

if errorlevel 1 (
    echo.
    echo ERREUR lors de la construction.
    pause
    exit /b 1
)

echo.
echo ======================================================
echo   TERMINE !
echo   Fichier : dist\Juste le son.exe
echo ======================================================
echo.
pause
