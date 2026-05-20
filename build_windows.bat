@echo off
REM ============================================================
REM  GestCredit Pro - Script de compilation Windows
REM  Lancez ce fichier en tant qu'administrateur.
REM ============================================================
REM  PREREQUIS :
REM    1. Python 3.10+ installe (python.org)
REM    2. pip install pyinstaller pillow
REM    3. NSIS installe (nsis.sourceforge.io)
REM ============================================================

echo.
echo ========================================
echo   GestCredit Pro - Build System
echo ========================================
echo.

REM -- Etape 1 : Creer l'icone ICO
echo [1/3] Conversion de l'icone PNG vers ICO...
python make_icon.py
if errorlevel 1 (
    echo.
    echo ERREUR : Impossible de creer l'icone.
    echo Verifiez que Pillow est installe : pip install pillow
    echo.
    pause & exit /b 1
)
echo   OK : icon.ico cree

REM -- Etape 2 : Compiler l'EXE avec PyInstaller
echo.
echo [2/3] Compilation de l'EXE avec PyInstaller...
echo   Patience, cela peut prendre 2 a 5 minutes...
echo.
pyinstaller GestCreditPro.spec --clean --noconfirm
if errorlevel 1 (
    echo.
    echo ERREUR : La compilation PyInstaller a echoue.
    echo Verifiez que PyInstaller est installe : pip install pyinstaller
    echo.
    pause & exit /b 1
)
echo   OK : dist\GestCreditPro.exe cree

REM -- Etape 3 : Creer l'installateur NSIS
echo.
echo [3/3] Creation de l'installateur NSIS...
where makensis >nul 2>&1
if errorlevel 1 (
    echo.
    echo AVERTISSEMENT : NSIS non trouve dans le PATH.
    echo   - Telechargez NSIS sur : https://nsis.sourceforge.io
    echo   - Installez-le, puis relancez ce script
    echo   - Ou compilez manuellement : makensis installer.nsi
    echo.
    echo NOTE : Le fichier dist\GestCreditPro.exe est deja utilisable
    echo        sans installateur (EXE standalone).
) else (
    makensis installer.nsi
    if errorlevel 1 (
        echo.
        echo ERREUR : La creation de l'installateur NSIS a echoue.
        echo.
        pause & exit /b 1
    )
    echo   OK : GestCreditPro_Setup.exe cree
)

echo.
echo ========================================
echo   BUILD TERMINE avec succes !
echo ========================================
echo.
echo   EXE standalone  : dist\GestCreditPro.exe
echo   Installateur    : GestCreditPro_Setup.exe
echo.
echo   Pour generer une cle de licence pour un client :
echo     python activation.py
echo.
pause
