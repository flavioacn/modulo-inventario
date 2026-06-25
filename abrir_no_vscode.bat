@echo off
REM Abre esta pasta do projeto no VS Code com um duplo-clique.
cd /d "%~dp0"

where code >nul 2>&1
if %errorlevel%==0 (
    code .
    goto :eof
)

REM Caminho padrao de instalacao do VS Code (usuario)
set "CODECMD=%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd"
if exist "%CODECMD%" (
    "%CODECMD%" .
    goto :eof
)

echo Nao encontrei o comando "code" do VS Code.
echo Abra o VS Code manualmente e use: Arquivo ^> Abrir Pasta ^> esta pasta.
pause
