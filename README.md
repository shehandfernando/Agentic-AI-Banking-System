# Agentic AI Banking Fraud Detection System

## Project Description
This project is an advanced, enterprise-grade Agentic AI system built using **LangGraph** and **Python**. Designed for the high-stakes banking sector, it demonstrates modern asynchronous AI workflows that go far beyond simple chatbots. 

The architecture features a Multi-Agent system where a Supervisor delegates tasks to specialized sub-agents (Fraud, Support). It includes Retrieval-Augmented Generation (RAG) for policy searches, parallel tool execution, an autonomous Critic Agent for quality control, and LangSmith integration for complete enterprise observability. To ensure maximum security, the system utilizes LangGraph's memory checkpointers and `interrupt_before` functionality to route high-risk operations to a human Bank Manager for approval.

## Advanced Key Features
* **Multi-Agent Architecture:** A Supervisor AI dynamically routes customer requests to specialized "Fraud" or "Support" agents.
* **Retrieval-Augmented Generation (RAG):** The Support agent autonomously queries a simulated Vector Knowledge Base to accurately answer complex banking policy questions.
* **Self-Reflecting Critic Agent:** A dedicated validation node grades draft responses for professional tone and compliance, forcing rewrites if standards are not met.
* **Human-in-the-Loop (HITL):** Pauses graph execution for manual Bank Manager review on destructive actions (e.g., locking accounts).
* **Conversational Memory & State Persistence:** Maintains state across interactions and enables "Time Travel" debugging to view historical graph states.
* **Asynchronous & Parallel Execution:** Fully `async` Python backend capable of running multiple external tools simultaneously to reduce customer wait times.
* **Enterprise Observability:** Fully instrumented with LangSmith to trace token usage, tool latency, and agent decision-making in real-time.

## System Architecture Workflow

```mermaid
graph TD
    %% Define Styles
    classDef startEnd fill:#2d3436,stroke:#000,stroke-width:2px,color:#fff;
    classDef process fill:#0984e3,stroke:#000,stroke-width:2px,color:#fff;
    classDef decision fill:#fdcb6e,stroke:#000,stroke-width:2px,color:#2d3436;
    classDef tool fill:#00b894,stroke:#000,stroke-width:2px,color:#fff;
    classDef agent fill:#6c5ce7,stroke:#000,stroke-width:2px,color:#fff;

    %% Nodes
    Start((Customer Request)):::startEnd
    Supervisor[Supervisor Agent]:::agent
    Support[Support/RAG Agent]:::agent
    Fraud[Fraud Agent]:::agent
    Tools[[Parallel Tool Execution]]:::tool
    Generate[Generate Draft]:::process
    Critic{Critic Agent Validation}:::decision
    RiskCheck[Risk Check / Manager Override]:::process
    End((Final Response)):::startEnd

    %% Edges
    Start --> Supervisor
    Supervisor -->|Policy / Balance| Support
    Supervisor -->|Fraud Report| Fraud
    Support --> Tools
    Fraud --> Tools
    Tools -->|Retrieve Data| Generate
    Generate --> Critic
    
    %% Conditional Routing
    Critic -->|Rejected / Retry| Generate
    Critic -->|Approved or Max Retries| RiskCheck
    
    RiskCheck --> End
```

## Setup and Installation Instructions

1. **Clone the repository:**
   ```bash
   git clone <your-repository-url>
   cd banking_agent
   ```

2. **Install dependencies:**
   Ensure you have Python 3.9+ installed, then run:
   ```bash
   python -m pip install -r requirements.txt
   ```

3. **Configure LangSmith (Optional but Recommended for Tracing):**
   If you have a LangChain API key, set your environment variables before running the application.
   
   *Windows (PowerShell):*
   ```powershell
   $env:LANGCHAIN_TRACING_V2="true"
   $env:LANGCHAIN_API_KEY="your-api-key-here"
   $env:LANGCHAIN_PROJECT="Banking-Agent-Project"
   ```
   
   *Mac/Linux:*
   ```bash
   export LANGCHAIN_TRACING_V2="true"
   export LANGCHAIN_API_KEY="your-api-key-here"
   export LANGCHAIN_PROJECT="Banking-Agent-Project"
   ```

## Usage

### 1. Run the Main Agentic Workflow
To simulate the complete Agentic AI process, run:
```bash
python main.py
```
* **Fraud Scenario:** The terminal will simulate a high-risk request, route it to the Fraud Agent, execute tools in parallel, grade the output, and **pause execution**. You will be prompted to type `approve` or `reject` as the Bank Manager.
* **Testing RAG:** You can change the `initial_state` string inside `main.py` to *"How long does a refund take for a stolen card?"* to watch the Supervisor seamlessly route to the Support Agent and trigger a Knowledge Base lookup.

### 2. Run the State Persistence "Time Travel" Demo
To demonstrate that LangGraph is actively saving the state at every node (enabling debugging and rewinds), run the time travel script *after* you have run `main.py`:
```bash
python time_travel.py
```