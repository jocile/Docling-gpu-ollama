# Projeto de Conversão de PDF com Docling

Este projeto é uma aplicação baseada em script Python focada em converter documentos PDF em formatos estruturados usando a biblioteca `docling`, com otimizações para execução em GPU (CUDA).

## Comandos Essenciais

- **Ativar ambiente virtual (Windows):** `.\meu_ambiente\Scripts\activate`
- **Executar a conversão:** `python convertpdf.py`

## Arquitetura e Estrutura

- `convertpdf.py`: Script principal que instancia o `DocumentConverter` e configura o pipeline (`ThreadedPdfPipelineOptions`).
- `pdfs/`: Pasta reservada para os arquivos em PDF que precisam ser processados. *(Nota: Ao ler arquivos, certifique-se de direcionar o script para esta pasta)*.
- `meu_ambiente/`: Virtual Environment com as dependências instaladas.

## Convenções do Projeto

- **Logs ao invés de Prints:** Utilize a biblioteca `logging` para instrumentação, tempos de execução e informações de depuração. Evite `print()`.
- **Caminhos de Arquivos (Paths):** Sempre utilize o `pathlib.Path` para resolver diretórios relativos. Exemplo: `Path(__file__).parent / "pdfs"`.
- **Desempenho:** Ao modificar o script de conversão, sempre busque preservar o uso de instâncias apropriadas de opções do pipeline, como tamanho dos lotes de layout e OCR (`layout_batch_size`, `ocr_batch_size`), além do `AcceleratorDevice.CUDA`.
