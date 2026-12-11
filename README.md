# Assistente de Editais com RAG

Assistente que responde perguntas sobre editais em PDF (bolsas, processos seletivos, concursos, calendários) **citando o documento e a página** de onde tirou a resposta. Quando a informação não está nos documentos, ele responde que não encontrou, em vez de inventar.

> Exemplo
> **Pergunta:** Quando são as inscrições? *(filtrando editais do IMD)*
> **Resposta:** As inscrições estarão abertas no período de 25 de novembro de 2026 a 05 de dezembro de 2026. [Edital_001_2026_Acer_AEI_price.pdf, página 4]

Projeto de portfólio construído para aprender, na prática, **IA generativa com RAG** e **bancos NoSQL com busca vetorial**.

---

## Como funciona

O sistema segue as três etapas do RAG (*Retrieval-Augmented Generation*):

```mermaid
flowchart LR
    subgraph Indexação
        A[PDFs] --> B[Texto por página]
        B --> C[Chunks + metadados]
        C --> D[Embeddings]
        D --> E[(MongoDB Atlas)]
    end
    subgraph Consulta
        F[Pergunta + filtro] --> G[Embedding da pergunta]
        G --> H[Busca vetorial]
        E --> H
        H --> I[Top-k trechos com fonte]
        I --> J[Gemini]
        J --> K[Resposta + citação]
    end
```

1. **Indexação** (`indexar.py`): lê cada PDF página por página, divide o texto em pedaços (*chunks*) com sobreposição, gera o embedding de cada um e salva no MongoDB junto com os metadados.
2. **Recuperação** (`buscar.py`): transforma a pergunta em vetor com o mesmo modelo e busca os trechos mais parecidos no índice vetorial, aplicando filtros de metadados.
3. **Geração** (`buscar.py`): monta um prompt com regras, os trechos (cada um com a etiqueta da fonte) e a pergunta, e envia ao LLM.

### Cada chunk no MongoDB

```json
{
  "texto": "5.1. As inscrições estarão abertas no período de 25 de novembro...",
  "vetor": [0.05, 0.13, -0.03, "... 384 números"],
  "orgao": "imd",
  "tipo": "bolsa",
  "ano": 2026,
  "nome_arquivo": "Edital_001_2026_Acer_AEI_price.pdf",
  "pagina": 4
}
```

- `texto` é o que o LLM lê; `vetor` é o que a busca compara.
- `orgao`, `tipo` e `ano` servem para **filtrar** a busca.
- `nome_arquivo` e `pagina` servem para **citar a fonte**.

---

## Tecnologias

| Parte | Escolha | Por quê |
|---|---|---|
| Leitura de PDF | PyMuPDF | Rápido e mantém bem a ordem do texto; leitura página por página para a citação |
| Embeddings | `paraphrase-multilingual-MiniLM-L12-v2` (sentence-transformers) | Multilíngue, leve, roda em CPU e gera vetores de 384 dimensões |
| Banco | MongoDB Atlas (plano gratuito) | Documentos flexíveis (editais têm metadados diferentes) e busca vetorial nativa, sem banco vetorial separado |
| Busca | Atlas Vector Search (`$vectorSearch`, similaridade de cosseno) | Busca aproximada (ANN) com filtro por metadados |
| LLM | Gemini `gemini-3.5-flash-lite` (plano gratuito) | Bom em português, custo zero; os editais são públicos |

---

## Decisões técnicas

- **Chunks de 500 caracteres com 200 de sobreposição:** em testes, pedaços menores colocaram o trecho certo entre os 3 primeiros resultados; com 800 caracteres, ele ficava fora do top 5.
- **Modelo de embedding multilíngue:** separou melhor frases de mesmo sentido em português do que um modelo treinado em inglês.
- **Filtro por metadados:** evita misturar editais com termos parecidos, como as datas de inscrição de editais diferentes.
- **LLM leve:** a chamada ao LLM era o gargalo de latência; a busca vetorial leva menos de 0,5 s.

---

## Como rodar

**Pré-requisitos:** Python 3.12, uma conta no MongoDB Atlas e uma chave da API do Gemini.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Copie o `.env.example` para `.env` e preencha:

```
MONGODB_URI=sua_string_de_conexao
GEMINI_API_KEY=sua_chave
```

No Atlas, crie um índice **Vector Search** chamado `indice_vetorial` na collection `rag_editais.chunks`:

```json
{
  "fields": [
    { "type": "vector", "path": "vetor", "numDimensions": 384, "similarity": "cosine" },
    { "type": "filter", "path": "orgao" },
    { "type": "filter", "path": "tipo" },
    { "type": "filter", "path": "ano" },
    { "type": "filter", "path": "nome_arquivo" }
  ]
}
```

Depois:

```bash
python indexar.py
python buscar.py
```

---

## Estrutura

```
rag-editais/
├── data/pdfs/            editais públicos usados no teste
├── dividir_texto.py      chunking com sobreposição
├── gerar_chunks.py       lê o PDF e monta os chunks com metadados
├── indexar.py            gera embeddings e salva no MongoDB
├── buscar.py             busca vetorial com filtro + resposta com o Gemini
└── experimentos/         testes de embeddings, leitura de PDF e latência
```

---

## Limitações conhecidas

- **Sinônimos confundem a busca:** "inscrição" e "cadastramento" ficam próximos de "matrícula" para o modelo de embedding.
- **Tabelas** (como cronogramas) perdem a estrutura na extração de texto.
- **PDFs escaneados** não têm camada de texto e ainda não são suportados (precisariam de OCR).
- O cabeçalho repetido no início de cada página entra no primeiro chunk da página como ruído.
- A pergunta e o filtro ainda ficam fixos no `buscar.py`.

## Próximos passos

- [ ] API com FastAPI (`/documentos` para enviar PDF, `/perguntar`)
- [ ] Conjunto de avaliação com perguntas de resposta conhecida, medindo se o trecho certo aparece no top-k (*recall@k*) e se a citação está correta
- [ ] Testar um modelo de embedding maior e comparar com a avaliação
- [ ] Modelo reserva quando o LLM estiver indisponível (erro 503)
- [ ] Remover cabeçalhos e rodapés repetidos antes do chunking
- [ ] Histórico de conversas no MongoDB
