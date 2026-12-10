import sqlite3
from contextlib import closing

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError

from database import DB_PATH
ph = PasswordHasher()


def verificar_login(nome, senha):
    """Confere o usuario no mesmo banco utilizado pelo restante do sistema."""
    with closing(sqlite3.connect(DB_PATH)) as banco:
        cursor = banco.execute(
            """
            SELECT senha_hash
            FROM usuarios
            WHERE nome = ?
            """,
            (nome,),
        )
        usuario = cursor.fetchone()

    if usuario is None or not usuario[0]:
        return False

    try:
        return ph.verify(usuario[0], senha)
    except (VerifyMismatchError, VerificationError):
        return False
