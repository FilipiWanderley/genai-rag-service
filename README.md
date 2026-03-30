# GenAI RAG Service

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Uvicorn](https://img.shields.io/badge/Uvicorn-ASGI-222222?logo=uvicorn&logoColor=white)](https://www.uvicorn.org/)
[![Repo](https://img.shields.io/badge/GitHub-genai--rag--service-181717?logo=github)](https://github.com/FilipiWanderley/genai-rag-service)

🇧🇷 Português | [🇺🇸 English](#english-version)

Serviço de perguntas e respostas com **RAG (Retrieval-Augmented Generation)**, focado em simplicidade para estudo, prototipação e evolução para produção.

## TL;DR

- Faça upload de texto em `/upload`
- Faça perguntas em `/ask`
- O backend recupera contexto por similaridade e responde com LLM
- Inclui frontend web em `GET /`

---

## Stack

- **FastAPI** para API HTTP
- **Pipeline RAG** em memória (chunking + embeddings + recuperação por similaridade)
- **Groq** para geração de resposta
- **Gemini Embeddings** para vetorização
- **Interface web** estática para upload e chat

---

## Sumário

- [TL;DR](#tldr)
- [Stack](#stack)
- [Visão geral](#visão-geral)
- [Arquitetura](#arquitetura)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Pré-requisitos](#pré-requisitos)
- [Configuração de ambiente](#configuração-de-ambiente)
- [Instalação](#instalação)
- [Como executar](#como-executar)
- [Deploy](#deploy)
- [Como usar](#como-usar)
- [API](#api)
- [Como o RAG funciona neste projeto](#como-o-rag-funciona-neste-projeto)
- [Limitações atuais](#limitações-atuais)
- [Roadmap priorizado](#roadmap-priorizado)
- [Boas práticas de segurança](#boas-práticas-de-segurança)
- [Troubleshooting](#troubleshooting)

---

## Visão geral

Este projeto permite:

1. Enviar texto bruto para indexação (`/upload`).
2. Fazer perguntas sobre o conteúdo indexado (`/ask`).
3. Obter respostas geradas por modelo de chat com base nos trechos recuperados por similaridade.

Também inclui uma interface web em `GET /` para facilitar upload e perguntas sem precisar usar apenas `curl`.

---

## Arquitetura

Fluxo principal:

1. **Upload de texto**  
   O texto é dividido em chunks com sobreposição.

2. **Embeddings**  
   Cada chunk vira vetor usando a API de embeddings (Gemini).

3. **Armazenamento em memória**  
   Chunks + vetores são guardados em um vector store em memória.

4. **Pergunta**  
   A pergunta também é vetorizada.

5. **Recuperação**  
   O sistema calcula similaridade cosseno e pega os `k` chunks mais relevantes.

6. **Geração de resposta**  
   O contexto recuperado é enviado ao modelo de chat (Groq), que responde ao usuário.

---

## Estrutura do projeto

```text
.
├── main.py                 # App FastAPI, rotas e frontend estático
├── config.py               # Settings carregadas do .env
├── schemas.py              # Schemas Pydantic de request/response
├── requirements.txt        # Dependências Python
├── routers/
│   ├── upload.py           # Endpoint de indexação
│   └── ask.py              # Endpoint de pergunta/resposta
├── rag/
│   ├── chunker.py          # Divisão de texto em chunks com overlap
│   ├── embedder.py         # Chamadas para embeddings
│   ├── retriever.py        # Vector store em memória + cosine similarity
│   └── pipeline.py         # Orquestração do RAG
└── static/
    └── index.html          # Interface web
```

---

## Pré-requisitos

- Python 3.9+ (recomendado 3.10+)
- Acesso à internet (para chamadas às APIs externas)
- Chaves válidas:
  - `GROQ_API_KEY`
  - `GEMINI_API_KEY`

---

## Configuração de ambiente

Crie (ou ajuste) o arquivo `.env` na raiz:

```env
GROQ_API_KEY=seu_token_groq
GEMINI_API_KEY=sua_chave_gemini
CHAT_MODEL=llama-3.1-8b-instant
EMBED_MODEL=gemini-embedding-001
CHUNK_SIZE=500
CHUNK_OVERLAP=50
DEFAULT_TOP_K=4
```

Observações:

- `CHAT_MODEL`, `EMBED_MODEL`, `CHUNK_SIZE`, `CHUNK_OVERLAP` e `DEFAULT_TOP_K` têm padrão no código.
- `GROQ_API_KEY` e `GEMINI_API_KEY` são obrigatórias.

---

## Instalação

Na raiz do projeto:

```bash
python3 -m pip install -r requirements.txt
```

---

## Como executar

```bash
python3 -m uvicorn main:app --host 0.0.0.0 --port 8001
```

Depois acesse:

- App web: `http://localhost:8001/`
- Swagger: `http://localhost:8001/docs`
- Redoc: `http://localhost:8001/redoc`

---

## Deploy

### Opção 1: Render (rápida para API)

1. Crie um **Web Service** apontando para este repositório.
2. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
3. Adicione variáveis de ambiente:
   - `GROQ_API_KEY`
   - `GEMINI_API_KEY`
   - `CHAT_MODEL` (opcional)
   - `EMBED_MODEL` (opcional)
   - `CHUNK_SIZE` (opcional)
   - `CHUNK_OVERLAP` (opcional)
   - `DEFAULT_TOP_K` (opcional)

### Opção 2: Railway

1. Crie um novo projeto e conecte o repositório.
2. Defina as mesmas variáveis de ambiente.
3. Use comando de start:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

### Opção 3: Docker

Exemplo de `Dockerfile`:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
```

Build e run:

```bash
docker build -t genai-rag-service .
docker run -p 8001:8001 --env-file .env genai-rag-service
```

---

## Como usar

### Pela interface web

1. Abra `http://localhost:8001/`.
2. Cole um texto no painel lateral de upload.
3. Clique em enviar para indexar.
4. Faça perguntas no chat.

### Via API (`curl`)

Indexar texto:

```bash
curl -X POST http://localhost:8001/upload \
  -H "Content-Type: application/json" \
  -d '{"text":"FastAPI é um framework web moderno para Python..."}'
```

Perguntar:

```bash
curl -X POST http://localhost:8001/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Qual o tema do texto?","top_k":4}'
```

---

## API

### `POST /upload`

Indexa texto no vector store em memória.

Request:

```json
{
  "text": "Conteúdo textual para indexação"
}
```

Response:

```json
{
  "message": "Text uploaded and indexed successfully",
  "chunks_added": 3,
  "total_chunks": 7
}
```

### `POST /ask`

Recebe pergunta, recupera chunks relevantes e gera resposta.

Request:

```json
{
  "question": "Pergunta do usuário",
  "top_k": 4
}
```

Response:

```json
{
  "answer": "Resposta gerada pelo modelo com base no contexto",
  "chunks_used": [
    "Trecho 1...",
    "Trecho 2..."
  ]
}
```

### `GET /`

Serve o frontend estático.

---

## Como o RAG funciona neste projeto

### 1) Chunking

- Divide texto em blocos de tamanho fixo (`chunk_size`).
- Reaproveita parte final do chunk anterior (`chunk_overlap`) para reduzir perda de contexto em fronteiras.

### 2) Embeddings

- Cada chunk vira vetor numérico com `embedContent` do Gemini.
- A pergunta também vira vetor.

### 3) Recuperação

- O vector store calcula **similaridade cosseno** entre pergunta e chunks.
- Retorna os `k` mais relevantes.

### 4) Geração

- O contexto recuperado é montado em prompt de sistema.
- O modelo de chat gera resposta final.

---

## Limitações atuais

- Armazenamento **somente em memória**:
  - reiniciar o servidor apaga os dados indexados.
- Sem autenticação/autorização.
- Sem persistência em banco vetorial externo.
- Sem upload de arquivo binário (o endpoint atual recebe texto bruto).
- Não há streaming de resposta no endpoint `/ask`.

---

## Roadmap priorizado

### P0 — Fundacional

- Persistir embeddings/chunks em banco vetorial (Qdrant/pgvector/Chroma).
- Adicionar autenticação para endpoints de escrita e consulta.
- Adicionar testes automatizados de API e pipeline RAG.

### P1 — Qualidade de resposta

- Introduzir reranking dos chunks recuperados.
- Adicionar metadados de fonte (documento, trecho, timestamp).
- Ajustar prompt e políticas de fallback para respostas sem contexto suficiente.

### P2 — Escalabilidade

- Cache de embeddings para evitar recomputação.
- Upload assíncrono de documentos longos.
- Modo streaming no `/ask` para UX melhor.

### P3 — Produto

- Suporte a ingestão de arquivos (`pdf`, `txt`, `md`) com parser.
- Histórico de sessões/conversas por usuário.
- Painel de observabilidade (latência, custo, taxa de erro).

---

## Boas práticas de segurança

- Nunca versione `.env`.
- Não compartilhe chaves de API em commits, prints ou issues.
- Se alguma chave tiver sido exposta, gere uma nova imediatamente no provedor.
- Em produção, use variáveis de ambiente seguras e rotação periódica de segredos.

---

## Troubleshooting

### Erro 422 ao chamar `/upload` ou `/ask`

- Verifique JSON e headers:
  - `Content-Type: application/json`
- Garanta que `text` e `question` não estejam vazios.

### Erro de autenticação nas APIs externas

- Confirme `GROQ_API_KEY` e `GEMINI_API_KEY`.
- Verifique limites/cotas dos provedores.

### Erro de conexão no frontend

- Confirme que o servidor está rodando na porta `8001`.
- Verifique se o navegador acessa `http://localhost:8001/docs`.

### Dependências não instalam

- Atualize pip e tente novamente:

```bash
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

---

## English Version

### Overview

This project is a **RAG (Retrieval-Augmented Generation) Q&A service** built with:

- **FastAPI** for HTTP APIs
- An in-memory **RAG pipeline** (chunking + embeddings + retrieval)
- **Groq** for answer generation
- **Gemini Embeddings** for vectorization
- A static **web UI** for text upload and chat

### TL;DR

- Upload text to `/upload`
- Ask questions via `/ask`
- The backend retrieves relevant context by similarity
- The chat model answers based on retrieved chunks
- Built-in web UI at `GET /`

### Project Structure

```text
.
├── main.py
├── config.py
├── schemas.py
├── requirements.txt
├── routers/
│   ├── upload.py
│   └── ask.py
├── rag/
│   ├── chunker.py
│   ├── embedder.py
│   ├── retriever.py
│   └── pipeline.py
└── static/
    └── index.html
```

### Requirements

- Python 3.9+ (3.10+ recommended)
- Internet access (external API calls)
- Valid keys:
  - `GROQ_API_KEY`
  - `GEMINI_API_KEY`

### Environment Setup

Create or update `.env` in the project root:

```env
GROQ_API_KEY=your_groq_token
GEMINI_API_KEY=your_gemini_key
CHAT_MODEL=llama-3.1-8b-instant
EMBED_MODEL=gemini-embedding-001
CHUNK_SIZE=500
CHUNK_OVERLAP=50
DEFAULT_TOP_K=4
```

### Installation

```bash
python3 -m pip install -r requirements.txt
```

### Run

```bash
python3 -m uvicorn main:app --host 0.0.0.0 --port 8001
```

Then open:

- Web app: `http://localhost:8001/`
- Swagger: `http://localhost:8001/docs`
- Redoc: `http://localhost:8001/redoc`

### API Quick Reference

#### `POST /upload`

Indexes raw text into the in-memory vector store.

Request:

```json
{
  "text": "Text content to index"
}
```

Response:

```json
{
  "message": "Text uploaded and indexed successfully",
  "chunks_added": 3,
  "total_chunks": 7
}
```

#### `POST /ask`

Embeds the question, retrieves top-k chunks, and generates an answer.

Request:

```json
{
  "question": "What is this text about?",
  "top_k": 4
}
```

Response:

```json
{
  "answer": "Model answer grounded on retrieved context",
  "chunks_used": [
    "Chunk 1...",
    "Chunk 2..."
  ]
}
```

### How RAG Works Here

1. **Chunking**: split text into overlapping chunks.
2. **Embedding**: convert chunks and question to vectors.
3. **Retrieval**: cosine similarity ranks the most relevant chunks.
4. **Generation**: prompt the chat model with retrieved context.

### Current Limitations

- In-memory storage only (data is lost on restart)
- No auth/authz yet
- No external vector database
- No binary file ingestion (endpoint expects raw text)
- No streaming responses on `/ask`

### Security Notes

- Never commit `.env`
- Never expose API keys in screenshots, logs, or issues
- Rotate compromised keys immediately
- Use secure environment variable management in production

### Troubleshooting

- **422 errors**: check JSON body and `Content-Type: application/json`
- **Auth failures**: validate `GROQ_API_KEY` and `GEMINI_API_KEY`
- **Frontend connection**: ensure server is running on port `8001`
