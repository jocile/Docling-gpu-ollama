import logging
from docling.document_converter import DocumentConverter

# Configurar o log
logging.basicConfig(level=logging.INFO)


def main():
    # 1. Instanciar o conversor (ele lida com PDFs, HTML, Word, etc., automaticamente)
    doc_converter = DocumentConverter()

    # 2. Fornecer a URL que você quer converter
    url = "https://cursos.ce.senac.br/categoria-produto/tecnologia-da-informacao/"

    logging.info(f"Iniciando a conversão de: {url}")

    # 3. Converter a página da web
    conv_result = doc_converter.convert(url)

    # 4. Salvar o resultado em Markdown
    output_md_path = "pagina_web.md"
    with open(output_md_path, "w", encoding="utf-8") as f:
        f.write(conv_result.document.export_to_markdown())

    logging.info(f"Página convertida com sucesso! Salvo em: {output_md_path}")


if __name__ == "__main__":
    main()
