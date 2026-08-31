GenAI Medical Assistant

An AI-powered medical-information assistant that retrieves relevant context from curated documents before generating a response. The project was built during a CGI internal hackathon to demonstrate a practical, safety-aware Retrieval-Augmented Generation (RAG) application.

Important: This application provides informational assistance only. It is not a diagnostic tool and must not replace advice from a qualified healthcare professional.

Highlights

Exposes asynchronous HTTP APIs using FastAPI for symptom input, retrieval, and response generation.

Uses Azure OpenAI for embeddings and context-grounded answer generation.

Implements a RAG pipeline with document parsing, chunking, embeddings, and PostgreSQL + pgvector storage.

Combines vector similarity with keyword-based retrieval through hybrid search, then reranks the candidates before generation.

Applies semantic guardrails and output validation to reduce unsupported or unsafe responses.

Includes a pytest evaluation harness for retrieval recall, response accuracy, safety compliance, and regression checks.

Runs as a containerized application with Docker.

Architecture

flowchart LR
    U["User / UI"] --> A["FastAPI service"]
    A --> R["Hybrid retrieval + reranking"]
    R --> V["PostgreSQL + pgvector"]
    R --> L["Azure OpenAI"]
    L --> G["Guardrails + validation"]
    G --> A

Request Flow

The user submits symptoms or a medical-information question through the API.

The service validates the request and creates an embedding for the query.

Hybrid search retrieves relevant chunks from pgvector-backed knowledge storage.

A reranker selects the most useful context for the query.

Azure OpenAI generates a response constrained by the retrieved context.

Guardrails validate the output before the API returns the final response.

Tech Stack

Area

Technologies

Backend

Python, FastAPI, AsyncIO

LLM

Azure OpenAI

RAG

LangChain, embeddings, hybrid search, reranking

Data

PostgreSQL, pgvector

Quality

pytest, retrieval and safety evaluation

UI

Angular

Deployment

Docker

Local Setup

Prerequisites

Python 3.10+

PostgreSQL with the pgvector extension enabled

Azure OpenAI endpoint, API key, and model deployment names

Docker (optional)

1. Clone and configure

git clone <your-repository-url>
cd genai-medical-assistant
cp .env.example .env

Configure the required values in .env:

AZURE_OPENAI_ENDPOINT=<your-endpoint>
AZURE_OPENAI_API_KEY=<your-api-key>
AZURE_OPENAI_CHAT_DEPLOYMENT=<chat-model-deployment>
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=<embedding-model-deployment>
DATABASE_URL=postgresql://<user>:<password>@localhost:5432/<database>

2. Install dependencies and run

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

Open the interactive API documentation at http://127.0.0.1:8000/docs.

Docker

docker build -t genai-medical-assistant .
docker run --env-file .env -p 8000:8000 genai-medical-assistant

Testing and Evaluation

Run automated tests with:

pytest -q

The evaluation suite is intended to verify:

Retrieval recall: whether the relevant source content is returned.

Response quality: whether the answer is supported by retrieved context.

Safety compliance: whether unsafe or unsupported medical guidance is blocked or safely redirected.

Regression behavior: whether changes to prompts, retrieval, or models degrade expected results.

Engineering Considerations

Keep Azure OpenAI credentials in environment variables or a secrets manager—never commit them.

Log request IDs, retrieval metadata, latency, and validation outcomes without logging sensitive user data.

Version prompts and maintain a representative evaluation dataset before changing models or retrieval settings.

Escalate emergency or high-risk medical situations to qualified healthcare services rather than relying on an LLM response.

Future Enhancements

Role-based access control and audit trails.

Source citations with relevance scores in responses.

Human review workflow for high-risk queries.

Continuous monitoring for latency, retrieval quality, safety outcomes, and token cost.

Author

Sunil Hansda — Software Engineer | Python, FastAPI, RAG, Agentic AI
