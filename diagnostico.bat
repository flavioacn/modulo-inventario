@echo off
REM Diagnostico de conexao com o PostgreSQL.
REM Mostra na tela e grava em diag_log.txt (que pode ser enviado para analise).
setlocal
cd /d "%~dp0"

if not exist venv (
    echo ERRO: ambiente nao encontrado. Rode setup.bat primeiro.
    pause
    exit /b 1
)

call venv\Scripts\python.exe diagnostico.py > diag_log.txt 2>&1
type diag_log.txt
echo.
echo (Resultado salvo em diag_log.txt)
pause
endlocal
