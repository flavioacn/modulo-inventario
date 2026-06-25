@echo off
REM ============================================================
REM  Setup do Modulo de Inventario - Construcao Civil
REM  Cria o ambiente virtual, instala dependencias e roda testes
REM  Toda a saida e gravada em setup_log.txt para diagnostico.
REM ============================================================
setlocal
cd /d "%~dp0"
set LOG=setup_log.txt
echo Iniciando setup em %date% %time% > "%LOG%"

echo.
echo [1/4] Verificando Python e criando ambiente virtual (venv)...
python --version >> "%LOG%" 2>&1
if errorlevel 1 (
    echo ERRO: 'python' nao encontrado no PATH. Instale o Python 3.10+ marcando
    echo "Add Python to PATH" no instalador, depois rode este arquivo de novo.
    echo Veja detalhes em %LOG%.
    pause
    exit /b 1
)
if not exist venv (
    python -m venv venv >> "%LOG%" 2>&1
) else (
    echo venv ja existe, pulando criacao.
)

echo.
echo [2/4] Atualizando pip...
call venv\Scripts\python.exe -m pip install --upgrade pip >> "%LOG%" 2>&1

echo.
echo [3/4] Instalando dependencias (requirements.txt)...
echo (isso pode levar 1-2 minutos; o progresso vai para %LOG%)
call venv\Scripts\python.exe -m pip install -r requirements.txt >> "%LOG%" 2>&1
if errorlevel 1 (
    echo.
    echo ERRO ao instalar dependencias. Abra o arquivo %LOG% e me envie as
    echo ultimas linhas - posso apontar a correcao exata.
    pause
    exit /b 1
)

echo.
echo [4/4] Rodando os testes...
call venv\Scripts\python.exe -m pytest -q
call venv\Scripts\python.exe -m pytest -q >> "%LOG%" 2>&1

echo.
echo ============================================================
echo  Ambiente pronto! Para iniciar o sistema, rode: run.bat
echo  Depois abra http://localhost:8000 no navegador.
echo  (Log completo do setup em %LOG%)
echo ============================================================
pause
endlocal
