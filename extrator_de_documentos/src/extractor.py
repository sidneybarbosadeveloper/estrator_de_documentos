from datetime import datetime
from io import BytesIO
from pathlib import Path
import re
from typing import Union

import pdfplumber
from schemas import DocumentoExtraido

REGEX_CNPJ = re.compile(r"\b(\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2})\b")
REGEX_CHAVE_LABEL = re.compile(r"Chave\s*de\s*Acesso[:\s]*([\d\s]{44,60})", re.IGNORECASE)
REGEX_CHAVE_RAW = re.compile(r"\b(\d{44})\b")
REGEX_NUMERO = re.compile(r"(?:N[º°o\.]?\s*(?:NF-?e|CT-?e|Documento)[:\s]*)([\d\.]+)", re.IGNORECASE)
REGEX_DATA = re.compile(r"(?:Data\s*de\s*Emiss[ãa]o|Emiss[ãa]o)[:\s]*(\d{2}/\d{2}/\d{4})", re.IGNORECASE)
REGEX_VALOR = re.compile(r"(?:Valor\s*Total(?:\s*da\s*Nota|\s*do\s*Servi[çc]o)?)[:\s]*R?\$?\s*([\d\.]+,\d{2})", re.IGNORECASE)
REGEX_RAZAO = re.compile(r"(?:Emitente|Raz[ãa]o\s*Social)[:\s]*(.+)", re.IGNORECASE)
REGEX_UF = re.compile(r"(?:UF\s*Destino|Destino)[:\s]*([A-Z]{2})\b")


def extrair_texto_pdf(fonte: Union[Path, str, bytes]) -> str:
    stream = BytesIO(fonte) if isinstance(fonte, (bytes, bytearray)) else fonte
    paginas = []
    with pdfplumber.open(stream) as pdf:
        for page in pdf.pages:
            texto = page.extract_text() or ""
            if texto.strip():
                paginas.append(texto)
    return "\n".join(paginas)


def extrair_texto_ocr(fonte: Union[Path, str, bytes]) -> str:
    try:
        from PIL import Image
        import pytesseract
    except ImportError as exc:
        raise RuntimeError(
            "Instale Pillow e pytesseract (além do Tesseract no sistema) para ler imagens."
        ) from exc

    img = Image.open(BytesIO(fonte)) if isinstance(fonte, (bytes, bytearray)) else Image.open(fonte)
    return pytesseract.image_to_string(img, lang="por")


def parse_valor_brl(valor_str: str) -> float:
    return float(valor_str.replace(".", "").replace(",", "."))


def extrair_chave_acesso(texto: str) -> str | None:
    m_lbl = REGEX_CHAVE_LABEL.search(texto)
    if m_lbl:
        digitos = re.sub(r"\D", "", m_lbl.group(1))
        if len(digitos) == 44:
            return digitos
    m_raw = REGEX_CHAVE_RAW.search(texto)
    return m_raw.group(1) if m_raw else None


def extrair_documento(fonte: Union[Path, str, bytes], nome_arquivo: str) -> DocumentoExtraido:
    ext = Path(nome_arquivo).suffix.lower()
    if ext == ".pdf":
        texto = extrair_texto_pdf(fonte)
        metodo = "pdfplumber"
    elif ext in {".png", ".jpg", ".jpeg", ".tiff"}:
        texto = extrair_texto_ocr(fonte)
        metodo = "ocr_tesseract"
    else:
        raise ValueError(f"Formato não suportado: {ext}")

    return parsear_texto_fiscal(texto=texto, nome_arquivo=nome_arquivo, metodo=metodo)


def parsear_texto_fiscal(texto: str, nome_arquivo: str, metodo: str = "pdfplumber") -> DocumentoExtraido:
    tipo = "CT-e" if re.search(r"\bCT-?e\b", texto, re.IGNORECASE) else "NF-e"

    m_num = REGEX_NUMERO.search(texto)
    m_cnpj = REGEX_CNPJ.search(texto)
    m_data = REGEX_DATA.search(texto)
    m_valor = REGEX_VALOR.search(texto)
    m_razao = REGEX_RAZAO.search(texto)
    m_uf = REGEX_UF.search(texto)
    chave = extrair_chave_acesso(texto)

    faltando = [
        campo
        for campo, match in [("Número", m_num), ("CNPJ", m_cnpj), ("Data", m_data), ("Valor Total", m_valor)]
        if not match
    ]
    if faltando:
        raise ValueError(f"Campos obrigatórios não encontrados em '{nome_arquivo}': {', '.join(faltando)}")

    return DocumentoExtraido(
        arquivo_origem=nome_arquivo,
        tipo_documento=tipo,
        numero_documento=m_num.group(1).replace(".", ""),
        chave_acesso=chave,
        cnpj_emitente=m_cnpj.group(1),
        razao_social_emitente=m_razao.group(1).strip() if m_razao else "Não informado",
        data_emissao=datetime.strptime(m_data.group(1), "%d/%m/%Y").date(),
        valor_total=parse_valor_brl(m_valor.group(1)),
        uf_destino=m_uf.group(1) if m_uf else None,
        metodo_extracao=metodo,
    )
