from io import StringIO
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from database import inicializar_banco, listar_documentos, salvar_documento
from extractor import extrair_documento

app = FastAPI(
    title="Extrator de Documentos Fiscais",
    description="Leitura de NF-e e CT-e (PDF/imagem) com validação de CNPJ e persistência em SQLite.",
    version="1.0.0",
)

inicializar_banco()


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/upload")
async def upload_documento(file: UploadFile = File(...)):
    conteudo = await file.read()
    try:
        doc = extrair_documento(conteudo, nome_arquivo=file.filename or "documento.pdf")
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    doc_id = salvar_documento(doc)
    return {"id": doc_id, "documento": doc.model_dump(mode="json")}


@app.get("/documentos")
def get_documentos():
    df = listar_documentos()
    return {"total": len(df), "registros": df.to_dict(orient="records")}


@app.get("/export/csv")
def export_csv():
    df = listar_documentos()
    buf = StringIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=documentos_extraidos.csv"},
    )
