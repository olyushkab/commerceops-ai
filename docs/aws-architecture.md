# AWS Architecture

## Overview

The architecture uses AWS managed services for application hosting, agent execution, data persistence, security, and monitoring.

## Infrastructure Components

| Component | AWS Service | Responsibility |
|---|---|---|
| LLM inference | Amazon Bedrock | Foundation model access |
| Agent execution | AgentCore Runtime | Managed agent execution |
| Agent monitoring | AgentCore Observability | Agent traces and execution visibility |
| Application hosting | ECS Fargate | FastAPI and Streamlit containers |
| Relational database | RDS PostgreSQL | Structured business data |
| Vector storage | PostgreSQL with pgvector | Embedding storage and retrieval |
| Document storage | Amazon S3 | Policy documents and supporting files |
| Container registry | Amazon ECR | Docker image storage |
| Credentials | Secrets Manager | Secure application credentials |
| Access management | IAM | Service permissions and roles |
| Networking | VPC | Network isolation |
| Infrastructure as Code | AWS CDK | Infrastructure provisioning |
| Monitoring | CloudWatch | Logs, metrics and alarms |
| CI/CD | GitHub Actions | Automated testing and deployment |

## Application Deployment

The application is packaged into Docker images and stored in ECR.

ECS Fargate hosts the web interface and FastAPI backend, while AgentCore Runtime provides a dedicated managed environment for agent execution.

Amazon Bedrock provides LLM inference. The agent accesses operational tools through MCP.

RDS PostgreSQL provides relational persistence and pgvector-based retrieval. S3 stores policy documents and supporting files.

## Security

IAM roles control access between AWS services. Secrets Manager stores sensitive credentials. The database operates within a private VPC network, while application traffic is protected through HTTPS.

Merchant authentication and authorization remain enforced at the application level.

## Infrastructure Management

AWS CDK defines the infrastructure as code. GitHub Actions automates testing, image builds, and deployment.

CloudWatch and AgentCore Observability provide centralized application and agent monitoring.

## Scalability

ECS Fargate supports independent scaling of application containers. AgentCore Runtime provides managed agent execution. RDS PostgreSQL supports persistent business data and vector retrieval.

Persistent shared state is required for reliable agent conversations across multiple application instances.
