from pathlib import Path
import sqlite3
import pandas as pd
from schemas import DocumentoExtraido

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB = BASE_DIR / "data" / "documentos.db"


def inicializar_banco(db_path: Path = DEFAULT_DB) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS documentos_extraidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                arquivo_origem TEXT NOT NULL,
                tipo_documento TEXT NOT NULL,
                numero_documento TEXT NOT NULL,
                chave_acesso TEXT,
                cnpj_emitente TEXT NOT NULL,
                cnpj_valido INTEGER NOT NULL,
                razao_social_emitente TEXT NOT NULL,
                data_emissao TEXT NOT NULL,
                valor_total REAL NOT NULL,
                uf_destino TEXT,
                metodo_extracao TEXT NOT NULL,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(tipo_documento, numero_documento, cnpj_emitente)
            )
            """
        )


def salvar_documento(doc: DocumentoExtraido, db_path: Path = DEFAULT_DB) -> int:
    inicializar_banco(db_path)
    with sqlite3.connect(db_path) as conn:
        cur = conn.execute(
            """
            INSERT OR REPLACE INTO documentos_extraidos (
                arquivo_origem, tipo_documento, numero_documento, chave_acesso,
                cnpj_emitente, cnpj_valido, razao_social_emitente, data_emissao,
                valor_total, uf_destino, metodo_extracao
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                doc.arquivo_origem,
                doc.tipo_documento,
                doc.numero_documento,
                doc.chave_acesso,
                doc.cnpj_emitente,
                int(doc.cnpj_valido),
                doc.razao_social_emitente,
                doc.data_emissao.isoformat(),
                doc.valor_total,
                doc.uf_destino,
                doc.metodo_extracao,
            ),
        )
        return cur.lastrowid


def listar_documentos(db_path: Path = DEFAULT_DB) -> pd.DataFrame:
    inicializar_banco(db_path)
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query("SELECT * FROM documentos_extraidos ORDER BY id DESC", conn)
