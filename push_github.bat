@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ================================================================
echo  Enviar projeto para o GitHub - flavioacn/modulo-inventario
echo ================================================================
echo.
echo PASSO 1 (faca isto ANTES, uma unica vez):
echo   Abra https://github.com/new e crie o repositorio:
echo     - Nome.......: modulo-inventario
echo     - Visibilidade: Private
echo     - NAO marque "Add a README" nem .gitignore nem license
echo.
echo Quando o repositorio vazio estiver criado, pressione uma tecla.
pause >nul

echo.
echo Configurando o endereco do repositorio...
git remote remove origin >nul 2>&1
git remote add origin https://github.com/flavioacn/modulo-inventario.git

echo Enviando os arquivos (na 1a vez o navegador vai abrir para login no GitHub)...
git push -u origin master

echo.
echo ----------------------------------------------------------------
echo  Se concluiu sem erro, acesse:
echo  https://github.com/flavioacn/modulo-inventario
echo.
echo  Se deu erro de autenticacao, faca o login que abriu no navegador
echo  e rode este arquivo novamente.
echo ----------------------------------------------------------------
pause
