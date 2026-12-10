"""Gerencia o caminho permanente do banco de dados do AgroPecuaria."""
from pathlib import Path
import os
import shutil
import sys

NOME_PASTA = "AgroPecuaria"
NOME_BANCO = "AgroPecuaria.db"


def obter_pasta_dados() -> Path:
    """Retorna a pasta de dados do usuario atual no Windows."""
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        base = Path(local_app_data)
    else:
        # Fallback para ambientes em que LOCALAPPDATA nao esteja definido.
        base = Path.home() / "AppData" / "Local"

    pasta = base / NOME_PASTA
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def obter_banco_inicial() -> Path:
    """Localiza o banco incluido no projeto ou no pacote PyInstaller."""
    pasta_execucao = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return pasta_execucao / NOME_BANCO


PASTA_DADOS = obter_pasta_dados()
DB_PATH = PASTA_DADOS / NOME_BANCO

# Na primeira execucao, copia o banco que acompanha o programa.
# Nas execucoes seguintes, nunca sobrescreve os dados ja existentes.
if not DB_PATH.exists():
    banco_inicial = obter_banco_inicial()
    if banco_inicial.is_file():
        shutil.copy2(banco_inicial, DB_PATH)
