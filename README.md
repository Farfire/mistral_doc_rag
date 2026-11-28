# Mistral Documentation RAG

[![CI](https://github.com/Farfire/mistral_doc_rag/actions/workflows/ci.yml/badge.svg)](https://github.com/Farfire/mistral_doc_rag/actions/workflows/ci.yml)

A local, full-stack retrieval-augmented generation demo for searching Mistral's documentation. The React client talks to a FastAPI backend, which retrieves relevant documentation and uses Mistral function calling to ground answers in those sources.

## Stack

- **Frontend:** React, TypeScript, Vite, Chakra UI
- **Backend:** FastAPI, Mistral AI, FAISS
- **Runtime:** Docker Compose

## Run locally

Requirements: Docker Desktop and a Mistral API key. A Google API key is optional and is used only by the weather endpoint.

```bash
cp backend/.env.example backend/.env
# Add your MISTRAL_API_KEY to backend/.env
docker compose build
docker compose run --rm backend python -m app.embed
docker compose up
```

Open the client at [http://localhost:5173](http://localhost:5173). The first index build embeds the checked-in documentation data and may take time and incur Mistral API usage. The generated FAISS index is stored locally and excluded from Git.

Each chat request carries only that browser's recent messages; the backend does not keep shared conversation state. This is a local demo. Add authentication and rate limiting before exposing the API to the internet.

## Project layout

- `frontend/` — chat UI and API client
- `backend/app/` — FastAPI routes, retrieval, and Mistral integration
- `backend/app/data/` — source documentation data; generated vector indexes stay local
- `backend/tests/` — request-history isolation checks

## Configuration and security

Copy `backend/.env.example` to `backend/.env`. `.env` files are ignored by Git and passed to the backend at runtime through Compose; secrets are never copied into the Docker image. Do not commit API keys.

## Checks

GitHub Actions runs backend unit checks and frontend lint/build on pushes and pull requests.
