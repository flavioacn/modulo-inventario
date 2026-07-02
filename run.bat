@echo off
REM ============================================================
REM  Inicia o Modulo de Inventario - Construcao Civil
REM  (rode setup.bat antes, na primeira vez)
REM ============================================================
setlocal
cd /d "%~dp0"

if not exist venv (
    echo ERRO: ambiente nao encontrado. Rode setup.bat primeiro.
    pause
    exit /b 1
)

echo Populando dados de exemplo (apenas se o banco estiver vazio)...
call venv\Scripts\python.exe seed_demo.py

echo.
echo Iniciando o servidor em http://localhost:8000  (Ctrl+C para parar)
call venv\Scripts\python.exe -m uvicorn inventario.main:app --reload
endlocal
