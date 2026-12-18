from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

BASE_DIR = Path(__file__).resolve().parent.parent
SAMPLES_DIR = BASE_DIR / "samples"

EXEMPLOS = [
    {
        "arquivo": "nfe_000412.pdf",
        "tipo": "NF-e",
        "numero": "000412",
        "emitente": "Industria Nordestina de Materiais Ltda",
        "cnpj": "11.222.333/0001-81",
        "data": "14/11/2026",
        "valor": "18.450,75",
        "uf": "BA",
        "chave": "29261111222333000181550010000004121000123456",
    },
    {
        "arquivo": "cte_009815.pdf",
        "tipo": "CT-e",
        "numero": "009815",
        "emitente": "Rodoviario Atlantico Transportes S/A",
        "cnpj": "06.990.590/0001-23",
        "data": "18/11/2026",
        "valor": "4.280,00",
        "uf": "SP",
        "chave": "35261106990590000123570010000098151000654321",
    },
    {
        "arquivo": "nfe_000519.pdf",
        "tipo": "NF-e",
        "numero": "000519",
        "emitente": "Distribuidora Bahia Sul Atacado Ltda",
        "cnpj": "33.000.167/0001-01",
        "data": "25/11/2026",
        "valor": "9.720,40",
        "uf": "PE",
        "chave": "29261133000167000101550010000005191000987654",
    },
    {
        "arquivo": "cte_010204.pdf",
        "tipo": "CT-e",
        "numero": "010204",
        "emitente": "Expresso Cerrado Cargas Ltda",
        "cnpj": "60.701.190/0001-04",
        "data": "02/12/2026",
        "valor": "6.150,90",
        "uf": "MG",
        "chave": "31261260701190000104570010000102041000112233",
    },
    {
        "arquivo": "nfe_000688.pdf",
        "tipo": "NF-e",
        "numero": "000688",
        "emitente": "Metalurgica Litoral Norte Industrial S/A",
        "cnpj": "00.000.000/0001-91",
        "data": "10/12/2026",
        "valor": "31.900,00",
        "uf": "PR",
        "chave": "29261200000000000191550010000006881000445566",
    },
]


def gerar_samples(output_dir: Path = SAMPLES_DIR) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    criados = []
    for item in EXEMPLOS:
        pdf_path = output_dir / item["arquivo"]
        c = canvas.Canvas(str(pdf_path), pagesize=A4)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, 780, f"DOCUMENTO AUXILIAR DE {item['tipo']} (SIMULACAO)")
        c.line(50, 770, 545, 770)

        c.setFont("Helvetica", 11)
        linhas = [
            f"Nº {item['tipo']}: {item['numero']}",
            f"Emitente: {item['emitente']}",
            f"CNPJ: {item['cnpj']}",
            f"Data de Emissao: {item['data']}",
            f"UF Destino: {item['uf']}",
            f"Chave de Acesso: {item['chave']}",
            f"Valor Total da Nota: R$ {item['valor']}",
        ]
        y = 735
        for linha in linhas:
            c.drawString(50, y, linha)
            y -= 26

        c.setFont("Helvetica-Oblique", 9)
        c.drawString(50, 100, "Documento ficticio gerado para testes locais de leitura.")
        c.save()
        criados.append(pdf_path)

    print(f"{len(criados)} PDFs de teste criados em {output_dir}")
    return criados


if __name__ == "__main__":
    gerar_samples()
