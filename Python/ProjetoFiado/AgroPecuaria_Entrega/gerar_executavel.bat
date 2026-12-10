@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo   GERADOR DO EXECUTAVEL - AGROPECUARIA
echo ============================================
echo.

where uv >nul 2>nul
if errorlevel 1 (
    echo ERRO: o comando uv nao foi encontrado.
    echo Instale o uv e execute este arquivo novamente.
    echo Guia: https://docs.astral.sh/uv/getting-started/installation/
    echo.
    pause
    exit /b 1
)

echo [1/2] Instalando as dependencias do projeto...
uv sync
if errorlevel 1 (
    echo.
    echo ERRO ao instalar as dependencias.
    pause
    exit /b 1
)

echo.
echo [2/2] Gerando AgroPecuaria.exe...
uv run flet pack main.py --name AgroPecuaria --add-data "AgroPecuaria.db:."
if errorlevel 1 (
    echo.
    echo ERRO ao gerar o executavel.
    pause
    exit /b 1
)

echo.
echo Executavel criado em:
echo %CD%\dist\AgroPecuaria.exe
echo.
echo Copie AgroPecuaria.exe para o pendrive ou computador de destino.
echo O banco de dados sera mantido na pasta %%LOCALAPPDATA%%\AgroPecuaria.
echo.
pause
