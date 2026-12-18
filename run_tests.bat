@echo off
rem ==========================================================
rem  Lance les tests WebTours en une commande.
rem  - cree l'environnement Python la 1ere fois
rem  - demarre WebTours automatiquement (startserver.bat)
rem  - execute pytest puis ouvre le rapport HTML
rem  Exemples :
rem    run_tests.bat                  tous les tests
rem    run_tests.bat -m ft            seulement les tests fonctionnels
rem    run_tests.bat --browser edge   avec Edge
rem  Dossier WebTours different : set WT_HOME=C:\chemin\WebTours
rem ==========================================================
setlocal
cd /d "%~dp0"

if not exist venv\Scripts\python.exe (
    echo [setup] creation de l'environnement Python...
    python -m venv venv || (echo Python introuvable. Installez Python 3.10+ et cochez "Add to PATH". & exit /b 1)
)
call venv\Scripts\activate
python -m pip install -q -r requirements.txt || exit /b 1

pytest %*
set RC=%ERRORLEVEL%

if not defined JENKINS_URL if exist reports\report.html start "" reports\report.html
exit /b %RC%
