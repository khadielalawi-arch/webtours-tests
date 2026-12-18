@echo off
rem Demarre WebTours a la main (pour tester l'application sans lancer pytest).
rem Dossier different : set WT_HOME=C:\chemin\WebTours avant de lancer ce script.
if "%WT_HOME%"=="" set "WT_HOME=D:\Web Tours 1.0\WebTours"
cd /d "%WT_HOME%" || (echo Dossier introuvable: %WT_HOME% & exit /b 1)
start "WebTours" startserver.bat
echo WebTours demarre. Ouvrez http://127.0.0.1:1080/WebTours/index.htm
