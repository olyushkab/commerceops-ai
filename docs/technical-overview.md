# Technical Overview

## Agent Orchestration

LangGraph manages stateful agent execution, including conversation history, conditional transitions, tool selection, and human approval.

Amazon Bedrock provides LLM inference. The agent uses tool calling to interact with operational business functions.

Source: `src/agent/`

## Retrieval-Augmented Generation

The RAG pipeline processes internal policy documents through ingestion, chunking, embedding generation, vector storage, retrieval, reranking, and grounded response generation.

Retrieval and generation are evaluated independently to identify quality issues at different stages.

Source: `src/rag/`

## Model Context Protocol

The MCP implementation separates tool providers from agent consumers. The server exposes business functions, while the client discovers available tools, converts their schemas, and executes requests.

Source: `src/mcp/`

## Backend API

FastAPI exposes REST endpoints for merchant records, shipments, inventory, listings, and related operational data.

Source: `src/api/`

## Security

The security layer implements merchant API key authentication, resource-level authorization, input validation, guardrails, and audit logging. Sensitive investigation submissions require human approval.

Source: `src/security/`

## Data Persistence

PostgreSQL stores structured business records and investigation data. ChromaDB stores document embeddings for semantic retrieval.

Source: `src/database/`

## Evaluation and Testing

The project includes separate RAG and generation evaluation scripts, evaluation datasets, stored experiment results, and automated tests using Pytest.

Source: `evaluations/` and `tests/`

## Containerization

Docker packages the application and its dependencies. Docker Compose defines the application and PostgreSQL services.
