@echo off
chcp 65001 >nul
title Data & AI Services - Meli Challenge

echo ============================================
echo   Data & AI Services - Meli Challenge
echo   Nicolas Nieto
echo ============================================
echo.

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python no encontrado
    pause
    exit /b 1
)
echo [OK] Python encontrado

if not exist "venv" (
    echo [*] Creando entorno virtual...
    python -m venv venv
)

echo [*] Activando entorno virtual...
call venv\Scripts\activate.bat

echo [*] Instalando dependencias...
pip install -q flask requests openai

echo.
echo [*] Iniciando servidor...
start http://localhost:5000
python app.py

pause
