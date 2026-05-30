@echo off
title Code Generator Pro
echo.
echo  =========================================
echo   ⚡  Code Generator Pro  v1.0
echo   SQL Server  C#  Python  JavaScript
echo  =========================================
echo.
python "%~dp0code_generator.py"
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo  [ERROR] Verifica que Python este instalado correctamente.
    pause
)
