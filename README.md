# Docling PDF Converter

Este projeto contém um script em Python (`convertpdf.py`) desenvolvido para processar e converter documentos PDF utilizando a biblioteca [Docling](https://docling-project.github.io/docling/). O script é otimizado para alta performance, fazendo uso de processamento multithread e aceleração via placa de vídeo (GPU/CUDA).

O Docling simplifica o processamento de documentos, analisando diversos formatos — incluindo a compreensão avançada de PDFs — e proporcionando integrações perfeitas com o ecossistema de IA de última geração.

## 🚀 Principais Funcionalidades

- **Aceleração por GPU (CUDA):** Utiliza o `AcceleratorDevice.CUDA` para otimizar o processamento dos modelos de extração.
- **Processamento Paralelo:** Faz uso do `ThreadedStandardPdfPipeline` para processamento multithread de PDFs.
- **Configuração de Lotes (Batching):** Otimização de memória e velocidade ajustando o tamanho dos lotes de layout (`layout_batch_size=64`) e tabelas (`table_batch_size=4`).
- **Profiling Integrado:** O script mede e exibe automaticamente o tempo de inicialização do pipeline, o tempo total de conversão e a taxa de processamento (páginas por segundo).
- **OCR Configurável:** Atualmente configurado para desativar o OCR (`do_ocr = False`) visando maior velocidade em documentos que já possuem texto digital, mas pode ser facilmente reativado.

## 🛠️ Estrutura do Projeto

- `convertpdf.py`: Script de conversão de PDFs focado em aceleração via VLM (Ollama) e placa de vídeo.
- `converthtml.py`: Script simplificado focado em processar e extrair dados diretamente de páginas web (HTML) via URL.
- `meu_ambiente/`: Ambiente virtual Python (`venv`) contendo todas as dependências isoladas (como `docling` e `torch` com suporte a CUDA).
- `pdfs/`: Diretório recomendado para armazenar os arquivos PDF locais que serão processados.

## 💻 Pré-requisitos e Instalação

As dependências já estão configuradas no ambiente virtual local. Para executar o projeto, você precisa de:

- Python 3.x
- Placa de vídeo NVIDIA compatível com CUDA (e os drivers corretos instalados, já que o PyTorch foi instalado com suporte ao CUDA 13.5).
- [Biblioteca Docling](https://docling-project.github.io/docling/getting_started/installation/)

## 🏃 Como Executar

1. **Ative o ambiente virtual:**
   No Windows (via PowerShell):

   ```powershell
   .\meu_ambiente\Scripts\Activate.ps1
   ```

2. **Execute o script de PDF:**

   ```bash
   python convertpdf.py
   ```

3. **Execute o script de Web (HTML):**

   ```bash
   python converthtml.py
   ```

## ⚙️ Customização

### Para PDFs (`convertpdf.py`)

Para processar seus próprios arquivos PDF, edite a seguinte linha no script:

```python
input_doc_path = Path(__file__).parent / "pdfs" / "seu_arquivo.pdf"
```

### Para Web/HTML (`converthtml.py`)

Para extrair texto de outras páginas da internet, altere a URL fornecida na variável `url` dentro do script:

```python
url = "https://sua-pagina-da-internet.com/"
```

## Obtendo o desempenho ideal da GPU com o Docling

Este guia descreve como maximizar o desempenho da GPU para pipelines do Docling. Ele aborda a seleção de dispositivos, as diferenças entre pipelines e fornece exemplos de código para configurar o tamanho do lote e a simultaneidade no pipeline VLM, tanto para Linux quanto para Windows.

> [!note] Observação
> Estratégias de melhoria e otimização para maximizar o desempenho da GPU são um tema em constante atualização. Consulte estas diretrizes regularmente para obter informações atualizadas.

### Tubulação padrão

Habilite a aceleração por GPU configurando o dispositivo acelerador e as opções de simultaneidade usando a API do Docling:

```python
from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions

# Configure accelerator options for GPU
accelerator_options = AcceleratorOptions(
    device=AcceleratorDevice.CUDA,  # or AcceleratorDevice.AUTO
)
```

O tamanho do lote e a simultaneidade para o processamento de documentos são controlados para cada etapa do pipeline da seguinte forma:

```python
from docling.datamodel.pipeline_options import (
    ThreadedPdfPipelineOptions,
)

pipeline_options = ThreadedPdfPipelineOptions(
    ocr_batch_size=8,  # default 4
    layout_batch_size=8,  # default 4
    table_batch_size=4,  # currently not using GPU batching
)
```

Ao definir um valor mais alto, `page_batch_size` os modelos Docling (em particular, a etapa de detecção de layout) serão executados em um modo de inferência em lote na GPU.

#### Exemplo completo

Para um exemplo completo, veja [gpu\_standard\_pipeline.py](https://docling-project.github.io/docling/examples/gpu_standard_pipeline/).

#### mecanismos OCR

Os mecanismos de OCR do Docling atuais dependem de bibliotecas de terceiros; portanto, o suporte a GPU depende da disponibilidade nos respectivos mecanismos.

A única configuração que se sabe funcionar no momento é o RapidOCR com o backend do PyTorch, que pode ser ativado através de

```python
pipeline_options = PdfPipelineOptions()
pipeline_options.ocr_options = RapidOcrOptions(
    backend="torch",
)
```

Mais detalhes na discussão do GitHub [#2451](https://github.com/docling-project/docling/discussions/2451).

### Pipeline VLM

Para melhor aproveitamento da GPU, utilize um servidor de inferência local. O Docling suporta servidores de inferência que expõem os endpoints de autocompletar do chat compatíveis com OpenAI. Por exemplo:

- vllm: `http://localhost:8000/v1/chat/completions` (disponível apenas no Linux)
- LM Studio: `http://localhost:1234/v1/chat/completions` (disponível para Linux e Windows)
- Ollama: `http://localhost:11434/v1/chat/completions` (disponível para Linux e Windows)

#### Inicie o servidor de inferência

Aqui está um exemplo de como iniciar o servidor de inferência [vllm](https://docs.vllm.ai/) com parâmetros ideais para o Granite Docling.

```python
vllm serve ibm-granite/granite-docling-258M \
  --host 127.0.0.1 --port 8000 \
  --max-num-seqs 512 \
  --max-num-batched-tokens 8192 \
  --enable-chunked-prefill \
  --gpu-memory-utilization 0.9
```

#### Configurar Docling

Configure o pipeline VLM usando as opções VLM do Docling:

```python
from docling.datamodel.pipeline_options import VlmPipelineOptions

vlm_options = VlmPipelineOptions(
    enable_remote_services=True,
    vlm_options={
        "url": "http://localhost:8000/v1/chat/completions",  # or any other compatible endpoint
        "params": {
            "model": "ibm-granite/granite-docling-258M",
            "max_tokens": 4096,
        },
        "concurrency": 64,  # default is 1
        "prompt": "Convert this page to docling.",
        "timeout": 90,
    }
)
```

Além da concorrência, também precisamos definir o `page_batch_size` parâmetro Docling. Certifique-se de configurá-lo `settings.perf.page_batch_size >= vlm_options.concurrency`.

```python
from docling.datamodel.settings import settings

settings.perf.page_batch_size = 8  # default is 4
```

#### Modelos disponíveis

Tanto o LM Studio quanto o Ollama dependem do arquivo llama.cpp como mecanismo de execução. Para usar esse mecanismo, os modelos precisam ser convertidos para o formato gguf.

## Referências

- [Docling GPU Support](https://docling-project.github.io/docling/usage/gpu/)
- [Docling video tutorial](https://www.youtube.com/watch?v=IGDaXFmb1NU)
- [Docling RTX Getting Started](https://docling-project.github.io/docling/getting_started/rtx/)
