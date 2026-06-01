**Course Creator: Distributed LangChain Multi-Agent System**

A distributed multi-agent system designed for **Azure Container Apps**, enabling autonomous course generation. This project demonstrates an **Agent-to-Agent (A2A)** architecture where a central **Orchestrator Agent** manages state and delegates tasks to specialized stateless worker agents (Researcher, Judge, Creator) via HTTP-based LangChain Tools.

**🏗 Architecture**

The system is composed of 4 independent microservices wrapped in Docker containers. They communicate over HTTP using a strict Pydantic schema.

```mermaid
graph TD

User\[User Client\] -->|POST /process| Orch\[Orchestrator Service\]

subgraph "Azure Container Apps Environment"

Orch -->|HTTP Tool Call| Res\[Researcher Agent\]

Orch -->|HTTP Tool Call| Judge\[Judge Agent\]

Orch -->|HTTP Tool Call| Create\[Creator Agent\]

end

Res -->|Search| Web\[OpenRouter/Web\]

Judge -->|Eval| LLM\[OpenRouter LLM\]

Create -->|Write| LLM\[OpenRouter LLM\]
```

- **Orchestrator:** Uses an LLM (GPT-4o) to plan the workflow. It treats remote microservices as LangChain Tools.
- **Researcher:** A functional agent equipped with search capabilities.
- **Judge:** An analytical agent that critiques content for quality and flow.
- **Creator:** A creative agent that synthesizes research and feedback into final Markdown output.

**📂 Directory Structure (Monorepo)**

```text
/course-creator-langchain
├── docker-compose.yml # Local orchestration simulating Azure
├── .env # API Keys (not committed)
├── shared_protocol/ # Shared Pydantic schemas (A2A Contract)
├── orchestrator/ # Coordinator Agent (LangChain + FastAPI)
├── researcher/ # Worker Agent (LangChain + FastAPI)
├── judge/ # Worker Agent (LangChain + FastAPI)
└── creator/ # Worker Agent (LangChain + FastAPI)
```

**🚀 Getting Started**

**Prerequisites**

- **Docker Desktop** & **Docker Compose**
- **Python 3.11+**
- **OpenRouter API Key** (or OpenAI/Anthropic direct keys)

**1\. Configuration**

Create a .env file in the root directory:

```ini
\# .env
OPENROUTER_API_KEY=sk-or-v1-your-key-here
```
**2\. Build and Run**

Use Docker Compose to spin up the cluster locally. This builds all 4 microservices and creates an internal network.

```bash
docker-compose up --build
```

- **Orchestrator:** <http://localhost:8000>
- **Worker Agents:** <http://localhost:8080> (internal network only)

**⚡ Usage**

Trigger the generation workflow by sending a request to the **Orchestrator**.

**Endpoint:** POST /create-course

**cURL Example:**

```bash
curl -X POST <http://localhost:8000/process?topic=Quantum%20Computing>
```

**Expected Workflow (Logs)**

- **Orchestrator** receives request -> Calls **Researcher**.
- **Researcher** performs web search -> Returns facts.
- **Orchestrator** sends facts to **Judge**.
- **Judge** critiques and outlines structure -> Returns outline.
- **Orchestrator** sends outline + notes to **Creator**.
- **Creator** generates final Markdown -> Returns content.
- **Orchestrator** returns final JSON response to user.

**☁️ Azure Deployment Guide**

This architecture is specifically designed for **Azure Container Apps (ACA)**.

- **Container Registry:** Push all 4 images to Azure Container Registry (ACR).
- **Create Container Apps:** Create 4 separate apps in the same ACA Environment.
- **Ingress Settings:**
  - **Orchestrator:** Ingress: External (Accepts traffic from public internet).
  - **Workers (Researcher/Judge/Creator):** Ingress: Internal (Only accepts traffic from apps within the environment).
- **Environment Variables:**  
    Update the Orchestrator's env vars to point to the Azure internal FQDNs:

```bash
- RESEARCHER_URL=<https://researcher.internal.purplecliff.azurecontainerapps.io>
- JUDGE_URL=<https://judge.internal.purplecliff.azurecontainerapps.io>
- CREATOR_URL=<https://creator.internal.purplecliff.azurecontainerapps.io>
```

**🛠 Tech Stack**

- **Framework:** [LangChain](https://www.google.com/url?sa=E&q=https%3A%2F%2Fpython.langchain.com%2F) (Agents, Tools, Chains)
- **API Interface:** [FastAPI](https://www.google.com/url?sa=E&q=https%3A%2F%2Ffastapi.tiangolo.com%2F)
- **LLM Provider:** [OpenRouter](https://www.google.com/url?sa=E&q=https%3A%2F%2Fopenrouter.ai%2F) (Access to Claude 3.5 Sonnet, GPT-4o, etc.)
- **Runtime:** Python 3.11 (Slim Docker Images)
- **Infrastructure:** Docker Compose / Azure Container Apps

**📜 License**

MIT