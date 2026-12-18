from pathlib import Path
import matplotlib.pyplot as plt
from database import inicializar_banco, listar_documentos, salvar_documento
from extractor import extrair_documento
from gerar_pdfs_exemplo import gerar_samples

BASE_DIR = Path(__file__).resolve().parent.parent
SAMPLES_DIR = BASE_DIR / "samples"
DOCS_DIR = BASE_DIR / "docs"


def main() -> None:
    if not list(SAMPLES_DIR.glob("*.pdf")):
        gerar_samples(SAMPLES_DIR)

    inicializar_banco()
    for pdf_file in sorted(SAMPLES_DIR.glob("*.pdf")):
        doc = extrair_documento(pdf_file, nome_arquivo=pdf_file.name)
        salvar_documento(doc)
        print(f"Processado: {pdf_file.name} -> {doc.tipo_documento} {doc.numero_documento} | R$ {doc.valor_total:,.2f}")

    df = listar_documentos()
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    plt.style.use("default")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), facecolor="#FFFFFF")
    fig.suptitle("Lote de Documentos Extraídos e Validados", fontsize=13.5, fontweight="bold", color="#111827")

    for ax in (ax1, ax2):
        ax.set_facecolor("#FFFFFF")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    df_plot = df.sort_values("valor_total")
    colors = ["#0D9488" if t == "NF-e" else "#475569" for t in df_plot["tipo_documento"]]
    bars = ax1.barh(df_plot["arquivo_origem"], df_plot["valor_total"], color=colors, height=0.52)
    ax1.grid(axis="x", linestyle=":", alpha=0.5, color="#9CA3AF")
    ax1.set_title("Valor por arquivo (R$)", fontsize=10.5, color="#1F2937")
    for b in bars:
        ax1.text(b.get_width() + 450, b.get_y() + b.get_height() / 2, f"R$ {b.get_width():,.2f}",
                 va="center", fontsize=8.5, color="#1F2937")
    ax1.set_xlim(0, df_plot["valor_total"].max() * 1.32)

    resumo_tipo = df.groupby("tipo_documento")["valor_total"].sum()
    ax2.pie(
        resumo_tipo.values,
        labels=[f"{k}\nR$ {v:,.2f}" for k, v in resumo_tipo.items()],
        autopct="%1.1f%%",
        colors=["#475569", "#0D9488"],
        textprops={"color": "#111827", "fontsize": 9.5},
        wedgeprops={"edgecolor": "#FFFFFF", "linewidth": 2},
    )
    ax2.set_title("Total por tipo fiscal", fontsize=10.5, color="#1F2937")

    plt.tight_layout(rect=[0, 0, 1, 0.91])
    out = DOCS_DIR / "app_preview.png"
    plt.savefig(out, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Resumo visual atualizado em {out}")


if __name__ == "__main__":
    main()
