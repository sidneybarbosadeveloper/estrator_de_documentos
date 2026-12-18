from datetime import date
import re
from typing import Optional
from pydantic import BaseModel, Field, field_validator


def validar_cnpj(cnpj: str) -> bool:
    digits = re.sub(r"\D", "", cnpj or "")
    if len(digits) != 14 or digits == digits[0] * 14:
        return False

    def calc_digito(base: str, pesos: list[int]) -> str:
        soma = sum(int(d) * p for d, p in zip(base, pesos))
        resto = soma % 11
        return "0" if resto < 2 else str(11 - resto)

    p1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    p2 = [6] + p1
    d1 = calc_digito(digits[:12], p1)
    d2 = calc_digito(digits[:12] + d1, p2)
    return digits[-2:] == d1 + d2


def formatar_cnpj(cnpj: str) -> str:
    d = re.sub(r"\D", "", cnpj)
    return f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:]}" if len(d) == 14 else cnpj


class DocumentoExtraido(BaseModel):
    arquivo_origem: str
    tipo_documento: str = Field(default="NF-e")
    numero_documento: str
    chave_acesso: Optional[str] = None
    cnpj_emitente: str
    cnpj_valido: bool = False
    razao_social_emitente: str
    data_emissao: date
    valor_total: float = Field(gt=0)
    uf_destino: Optional[str] = None
    metodo_extracao: str = Field(default="pdfplumber")

    @field_validator("cnpj_emitente")
    @classmethod
    def normalizar_cnpj(cls, v: str) -> str:
        return formatar_cnpj(v)

    def model_post_init(self, __context) -> None:
        self.cnpj_valido = validar_cnpj(self.cnpj_emitente)
