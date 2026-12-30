# Engineering Decisions

## Agent Orchestration

LangGraph was selected to provide explicit control over agent state, conditional execution, tool orchestration, and human approval workflows.

## Tool Integration

MCP provides a standardized interface between tool providers and AI applications. Separating tool discovery and execution from agent orchestration makes integrations easier to maintain and extend.

## Retrieval Architecture

RAG grounds model responses in internal policy documentation. Retrieval and generation are evaluated separately to distinguish retrieval failures from generation failures.

## Human Approval

Investigation analysis and submission are separate operations. Sensitive actions require explicit approval before execution, preventing rejected requests from being submitted.

## Data Storage

ChromaDB is used in the current implementation for vector storage. The AWS architecture uses PostgreSQL with pgvector to consolidate relational and vector persistence.

## Cloud Architecture

ECS Fargate hosts the application backend, while AgentCore Runtime provides a dedicated managed environment for agent execution. This separation allows the two workloads to scale independently.

## Infrastructure Management

AWS CDK provides reproducible, version-controlled infrastructure definitions. GitHub Actions automates testing and deployment workflows.
