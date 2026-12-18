# Extrator de Documentos Fiscais (PDF / OCR)

Utilitário em Python para ler NF-e e CT-e em PDF ou imagem, extrair os campos principais via regex, validar o CNPJ pelos dígitos verificadores e salvar tudo em SQLite.

Disponibilizei duas formas de uso no mesmo projeto: uma interface rápida em **Streamlit** para upload de arquivos e exportação em Excel, e uma API em **FastAPI** para integração com outros sistemas.

<img width="1800" height="720" alt="app_preview" src="https://github.com/user-attachments/assets/b9bbf5df-9a99-4108-83fe-34d13d739ff4" />

## Campos extraídos

- Tipo (`NF-e` ou `CT-e`) e número do documento
- Chave de acesso (44 dígitos)
- CNPJ e razão social do emitente (com validação matemática do CNPJ no Pydantic)
- Data de emissão, UF de destino e valor total

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

> Para imagens escaneadas (`.png`/`.jpg`), descomente `pytesseract` e `Pillow` no `requirements.txt` e tenha o binário do Tesseract instalado no sistema. Para PDFs nativos (`pdfplumber`) já funciona direto.

## Uso

Gerar 5 PDFs fictícios em `samples/` e processar em lote pelo terminal:

```bash
python src/processar_lote.py
```

Subir a tela web em Streamlit:

```bash
streamlit run src/app_streamlit.py
```

Subir a API FastAPI (documentação interativa em `http://127.0.0.1:8000/docs`):

```bash
uvicorn src.api:app --reload
```

### Endpoints da API

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| `GET` | `/health` | Verifica se a API está no ar |
| `POST` | `/upload` | Recebe um arquivo PDF/imagem, extrai os campos e grava no SQLite |
| `GET` | `/documentos` | Lista os registros salvos |
| `GET` | `/export/csv` | Baixa a base consolidada em CSV |

## Testes

```bash
pytest -v
```
