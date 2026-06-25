@echo off
REM ============================================================
REM  Configura o Modulo de Inventario para usar PostgreSQL
REM  Pre-requisitos:
REM    1) Ter rodado setup.bat (ambiente venv criado)
REM    2) Ter criado o banco scc_inventario (sql\create_database.sql)
REM    3) Ter preenchido a senha no arquivo .env
REM ============================================================
setlocal
cd /d "%~dp0"

if not exist venv (
    echo ERRO: ambiente nao encontrado. Rode setup.bat primeiro.
    pause
    exit /b 1
)

echo.
echo [1/2] Instalando o driver do PostgreSQL...
call venv\Scripts\python.exe -m pip install -r requirements-postgres.txt
if errorlevel 1 (
    echo ERRO ao instalar o driver. Veja a mensagem acima.
    pause
    exit /b 1
)

echo.
echo [2/2] Criando estrutura e dados de exemplo no banco...
call venv\Scripts\python.exe init_postgres.py
if errorlevel 1 (
    echo.
    echo Falhou ao inicializar o banco. Confira:
    echo  - o banco scc_inventario foi criado? (sql\create_database.sql)
    echo  - a senha no arquivo .env esta correta?
    echo  - o servico do PostgreSQL esta rodando?
    pause
    exit /b 1
)

echo.
echo ============================================================
echo  PostgreSQL configurado! Agora rode run.bat para iniciar.
echo ============================================================
pause
endlocal
