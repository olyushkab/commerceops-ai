# CommerceOps AI

### AI-powered E-commerce Operations Automation

CommerceOps AI is an intelligent operations application designed to automate merchant support workflows involving inventory discrepancies, product listing issues, and policy-related requests.

The application combines LLM-powered agents, Retrieval-Augmented Generation (RAG), tool calling, and human-in-the-loop workflows to investigate and resolve operational issues.

## Core Capabilities

- **AI Agent:** Stateful orchestration using LangGraph and Amazon Bedrock.
- **RAG:** Policy document ingestion, semantic retrieval, reranking, and grounded generation.
- **Tool Integration:** Dynamic tool discovery and execution through Model Context Protocol (MCP).
- **Human Approval:** Approval workflows for sensitive operational actions.
- **Security:** Merchant authentication, authorization, input validation, guardrails, and audit logging.
- **REST API:** FastAPI endpoints for operational data and business functions.
- **Evaluation:** Separate retrieval and generation evaluation frameworks.

## Technology Stack

Python · LangGraph · Amazon Bedrock · LangChain · MCP · FastAPI · PostgreSQL · ChromaDB · Docker · AWS

## Architecture

![CommerceOps AI Architecture](docs/images/architecture.svg)

## Technical Documentation

- [Technical Overview](docs/technical-overview.md)
- [AWS Architecture](docs/aws-architecture.md)
- [Engineering Decisions](docs/engineering-decisions.md)
- [Evaluation Framework](evaluations/README.md)

## Project Structure

| Directory | Responsibility |
|---|---|
| src/agent | Agent orchestration and LLM integration |
| src/api | REST API |
| src/database | Database schema and connections |
| src/mcp | MCP client and server |
| src/rag | Document ingestion, retrieval, and generation |
| src/security | Authentication and guardrails |
| src/tools | Business logic and operational tools |
| data | Policy documents and business datasets |
| evaluations | RAG and generation evaluation |
| tests | Automated tests |
| docs | Technical documentation |
