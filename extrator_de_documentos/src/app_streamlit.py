from io import BytesIO
import streamlit as st
from database import inicializar_banco, listar_documentos, salvar_documento
from extractor import extrair_documento

st.set_page_config(page_title="Extrator de Documentos", layout="wide")
inicializar_banco()

st.title("Extrator de Documentos Fiscais")
st.caption("Upload de NF-e e CT-e em PDF ou imagem com validação de CNPJ e gravação em SQLite.")

arquivos = st.file_uploader(
    "Selecione os arquivos (PDF, PNG, JPG)",
    type=["pdf", "png", "jpg", "jpeg"],
    accept_multiple_files=True,
)

if arquivos and st.button("Processar arquivos", type="primary"):
    salvos = 0
    for arq in arquivos:
        try:
            doc = extrair_documento(arq.read(), nome_arquivo=arq.name)
            salvar_documento(doc)
            salvos += 1
            st.success(
                f"{arq.name}: {doc.tipo_documento} {doc.numero_documento} | "
                f"CNPJ {doc.cnpj_emitente} ({'válido' if doc.cnpj_valido else 'inválido'}) | "
                f"R$ {doc.valor_total:,.2f}"
            )
        except Exception as exc:
            st.error(f"Falha em {arq.name}: {exc}")
    if salvos:
        st.toast(f"{salvos} arquivo(s) salvo(s).")

st.divider()
df = listar_documentos()

c1, c2, c3 = st.columns(3)
c1.metric("Documentos na base", len(df))
c2.metric("Valor total", f"R$ {df['valor_total'].sum():,.2f}" if not df.empty else "R$ 0,00")
c3.metric("CNPJs válidos", f"{int(df['cnpj_valido'].sum())}/{len(df)}" if not df.empty else "0/0")

st.dataframe(df, use_container_width=True)

if not df.empty:
    excel_buf = BytesIO()
    df.to_excel(excel_buf, index=False, engine="openpyxl")
    st.download_button(
        "Exportar para Excel (.xlsx)",
        data=excel_buf.getvalue(),
        file_name="documentos_validados.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
