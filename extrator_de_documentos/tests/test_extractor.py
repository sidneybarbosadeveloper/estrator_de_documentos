from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from schemas import validar_cnpj
from gerar_pdfs_exemplo import gerar_samples
from extractor import extrair_documento
from database import salvar_documento, listar_documentos


def test_validacao_cnpj():
    assert validar_cnpj("11.222.333/0001-81") is True
    assert validar_cnpj("06.990.590/0001-23") is True
    assert validar_cnpj("11.111.111/1111-11") is False
    assert validar_cnpj("11.222.333/0001-00") is False


def test_extracao_e_persistencia_pdfs(tmp_path):
    samples_dir = tmp_path / "samples"
    db_path = tmp_path / "test_docs.db"
    arquivos = gerar_samples(samples_dir)
    assert len(arquivos) == 5

    for arq in arquivos:
        doc = extrair_documento(arq, nome_arquivo=arq.name)
        assert doc.cnpj_valido is True
        assert doc.valor_total > 0
        assert doc.chave_acesso is not None and len(doc.chave_acesso) == 44
        salvar_documento(doc, db_path=db_path)

    df = listar_documentos(db_path=db_path)
    assert len(df) == 5
