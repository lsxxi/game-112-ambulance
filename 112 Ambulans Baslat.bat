@echo off
title 112 Ambulans
cd /d "%~dp0"
rem 1) Yan klasorlerde hazir bir Godot varsa onu kullanir.
set "GODOT=%~dp0..\..\tools\Godot_v4.7.2-stable_win64.exe"
if exist "%GODOT%" if exist "%~dp0.godot\imported" (start "" "%GODOT%" --path "%~dp0." & exit /b 0)
rem 2) Yoksa resmi Godot surumunu bir kereye mahsus indirir, dogrular ve oyunu acar.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0araclar\baslat.ps1"
if errorlevel 1 (echo. & echo Baslatilamadi. Yukaridaki mesaja bakin. & pause & exit /b 1)
