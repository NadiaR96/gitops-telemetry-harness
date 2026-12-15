# Agentic GitOps Telemetry Harness

[![Polyglot CI](https://github.com/NadiaR96/gitops-telemetry-harness/actions/workflows/ci.yml/badge.svg)](https://github.com/NadiaR96/gitops-telemetry-harness/actions/workflows/ci.yml)

An asynchronous, polyglot self-healing infrastructure pipeline that automatically ingests real-time machine telemetry, isolates system dependency risks, and leverages Google GenAI models to perform live infrastructure code remediation natively on disk.

```mermaid
graph TD
    %% Styling Profile Configurations
    classDef boundary fill:#f9f,stroke:#333,stroke-width:2px;
    classDef ruby fill:#A51401,stroke:#fff,stroke-width:1px,color:#fff;
    classDef go fill:#00ADD8,stroke:#fff,stroke-width:1px,color:#fff;
    classDef python fill:#3572A5,stroke:#fff,stroke-width:1px,color:#fff;
    classDef os fill:#7E7E7E,stroke:#fff,stroke-width:1px,color:#fff;

    %% Ingress Network Boundary
    A[GitHub Webhook Event] -->|HTTPS POST + HMAC SHA-256| B(1. INGRESS GATEWAY<br>server.rb)
    class B ruby;

    %% Ruby Subsystem Operations
    subgraph Ruby Runtime Layer [Puma Web Engine]
        B --> C{Verify Signature?}
        C -->|Unauthorized| D[HTTP 401 Unauthorized]
        C -->|Valid Token| E[HTTP 202 Accepted]
        E --> F[Process.detach Spawn]
    end

    %% Linux Kernel Subshell Hand-off
    F -->|Asynchronous Linux Subshell| G(2. TELEMETRY VALIDATOR<br>verify_harness_binary)
    class G go;

    %% Go Subsystem Operations
    subgraph Go Runtime Layer [Compiled Machine Binary]
        G --> H[Scan Code Workspace]
        H --> I{Infrastructure Fault?}
        I -->|Clean| J[Exit Code 0]
        I -->|Drift Detected| K[Stream Structured JSON Error Logs]
    end

    %% Python Agentic Orchestration Pipe
    K -->|Standard Error Stream Pipe stderr| L(3. ORCHESTRATOR GRAPH<br>trigger_agent_graph.py)
    class L python;

    %% Python & Gemini SDK Loop
    subgraph Python Runtime Layer [Isolated .venv Sandbox]
        L --> M[Parse Target File & Log Strings]
        M --> N[Invoke Google GenAI SDK Client]
        N -->|Request Core Inference| O[Cloud Layer: Gemini 3.5 Flash]
        O -->|Return Pure HCL Code Patch| P[Overwite Target Disk Matrix]
    end

    %% Bash Automation Output
    P -->|Native OS Shell Command| Q(4. AUTOMATED GIT LIFECYCLE<br>Bash Core Engine)
    class Q os;

    subgraph Linux Kernel System Shell
        Q --> R[Git Checkout Branch]
        Q --> S[Git Add Changed Files]
        Q --> T[Git Commit Conventional Message]
    end

    T --> U[SUCCESS: Autonomous GitOps Loop Sealed]
```

## 🏗️ System Architecture & Data Highway

This project is built as a decoupled, event-driven microservice distributed across three distinct programming runtime layers inside the Linux kernel:

1. **Ingress Gateway (Ruby 3.4 + Puma)**: Acts as the public-facing security perimeter. It ingests incoming webhook data payloads, validates payload integrity using cryptographic SHA-256 HMAC signature verification (`X-Hub-Signature-256`), and leverages an asynchronous background process thread to uncouple network ingress from downstream compute tasks.
2. **Telemetry Validator (Go 1.26 Binary)**: A compiled, high-velocity machine binary that drops into the system layer to audit cloned infrastructure configurations. If a resource dependency trap or configuration drift is detected, it streams structured JSON error telemetry directly out to the system's standard error (`stderr`) file descriptors.
3. **AI Graph Orchestrator (Python 3.12 + Isolated .venv)**: The core agentic layer. It intercepts the standard error stream pipe, extracts the target filename and error variables, and connects securely via the Google GenAI SDK to command a `gemini-3.5-flash` model to compile a syntactically valid infrastructure remediation patch.
4. **Automated Git Lifecycle (Bash Engine)**: Python automatically executes native Linux shell operations to overwrite the corrupted file, checks out an isolated Git feature branch, stages the corrected asset, and records a clean tracking log using Conventional Commit standards.

## 🚀 Native Linux Plumbing (Why This Architecture Is Resilient)

* **Inter-Process Communication (IPC)**: The pipeline operates by piping variables across independent process spaces natively, intercepting and consuming `stderr` buffers across multi-language boundaries without data truncation.
* **Kernel Process Decoupling**: To completely bypass hidden pipe buffer collisions and prevent inter-process subshell deadlocks, the Ruby gateway spawns the Python agent graph as an independent, detached background task using `Process.detach(spawn(...))`.
* **Workspace Sandbox Isolation**: Runtimes are strictly isolated from the global operating system paths using localized `mise` compiler version tracking and path-isolated Python virtual environments (`.venv`).

## 🛠️ Local Development & Setup

### Environment Variables
Inject your Google AI Studio credentials into your active Linux shell scope:
```bash
export GEMINI_API_KEY="your_api_key_here"
```

### Running the Loop
1. Initialize the background ingress gateway server:
```bash
ruby server.rb
```

2. Trigger an end-to-end self-healing test pass via `curl`:
```bash
SIG="sha256=$(openssl dgst -sha256 -hmac "development_secret_token" -r mock_push.json | awk '{print $1}')"

curl -X POST http://localhost:4567/payload \
  -H "Content-Type: application/json" \
  -H "X-Hub-Signature-256: $SIG" \
  --data-binary @mock_push.json

```
