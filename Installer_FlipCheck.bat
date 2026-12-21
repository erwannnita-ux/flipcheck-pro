@echo off
chcp 65001 >nul
title Installation de FlipCheck Pro

echo === 1/4 Verification de Python ===
python --version >nul 2>nul
if %errorlevel% neq 0 (
    echo Python absent, installation via winget...
    winget install --id Python.Python.3.12 -e --source winget --accept-package-agreements --accept-source-agreements
    echo.
    echo Python vient d'etre installe. Ferme cette fenetre et relance Installer_FlipCheck.bat.
    pause
    exit /b
)
echo Python detecte.

echo.
echo === 2/4 Installation des dependances (Flask, Gemini, Pydantic) ===
pip install --upgrade pip
pip install flask google-genai pydantic

echo.
echo === 3/4 Copie des fichiers sur le PC ===
set "DEST=%USERPROFILE%\FlipCheck-Pro"
if not exist "%DEST%" mkdir "%DEST%"
copy /Y "%~dp0index.html" "%DEST%\index.html" >nul
copy /Y "%~dp0server.py" "%DEST%\server.py" >nul

echo.
echo === 4/4 Configuration de la cle API Gemini ===
if "%GEMINI_API_KEY%"=="" (
    set /p USER_KEY="Colle ta cle GEMINI_API_KEY puis appuie sur Entree : "
    if not "%USER_KEY%"=="" (
        setx GEMINI_API_KEY "%USER_KEY%" >nul
        set "GEMINI_API_KEY=%USER_KEY%"
        echo Cle enregistree.
    ) else (
        echo Aucune cle saisie, l'app tournera en mode local sans IA.
    )
) else (
    echo Cle GEMINI_API_KEY deja configuree.
)

echo.
echo === Creation du lanceur FlipCheck.bat ===
(
echo @echo off
echo cd /d "%DEST%"
echo start "FlipCheck Server" /min python server.py
echo timeout /t 2 /nobreak ^>nul
echo if exist "%%LOCALAPPDATA%%\Programs\Opera GX\launcher.exe" (
echo     start "" "%%LOCALAPPDATA%%\Programs\Opera GX\launcher.exe" --app=http://127.0.0.1:5173
echo ^) else (
echo     start "" "http://127.0.0.1:5173"
echo ^)
) > "%USERPROFILE%\Desktop\FlipCheck.bat"

echo.
echo Termine ! Un raccourci FlipCheck.bat a ete cree sur le Bureau.
pause