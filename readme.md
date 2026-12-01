# async-rag-pipeline

Async RAG backend: **FastAPI + Redis Queue + Qdrant + Gemini**. Ask questions about your PDFs without blocking the API.

## How it works

```
Client → FastAPI → Redis Queue → RQ Worker → Qdrant (retrieval) → Gemini (answer)
```

1. `POST /chat` drops the question into a Redis queue and returns a `job_id` immediately.
2. A worker picks the job up, retrieves relevant chunks from Qdrant, and asks Gemini.
3. `GET /job-status` returns the answer once the job is finished.

## Tech stack

Python · FastAPI · Redis + RQ · Qdrant · LangChain · Gemini · Docker

## Setup

**1. Start Redis and Qdrant**

```bash
docker run -d --name rag-redis -p 6379:6379 redis
docker run -d --name rag-qdrant -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Add your API key** in a `.env` file:

```
GOOGLE_API_KEY=your_key_here
```

**4. Index your PDF** into Qdrant (run your indexing script once).

## Run

Open two terminals in the project folder.

**Terminal 1: API**

```bash
python main.py
```

**Terminal 2: Worker** (`SimpleWorker` is needed on Windows)

```bash
rq worker rag-queue --worker-class rq.SimpleWorker
```

## Usage

Open `http://localhost:8000/docs`, or use curl:

```bash
curl -X POST "http://localhost:8000/chat?query=what is this document about"
curl "http://localhost:8000/job-status?job_id=<job_id>"
```

Example response:

```json
{ "status": "finished", "result": "..." }
```

## Notes

- The queue name (`rag-queue`) must match in the API and the worker.
- Job results are kept in Redis for a limited time (`result_ttl`).