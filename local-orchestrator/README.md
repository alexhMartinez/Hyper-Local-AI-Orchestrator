# 🤖 LocalOrchestrator

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**LocalOrchestrator** is a production-ready, zero-cloud, terminal-native AI Orchestrator CLI. It is built to allow developers to leverage local Large Language Models (LLMs) to automatically plan, execute, and validate complex code refactors, entirely offline.

## ✨ Features

- **Zero-Cloud Architecture:** Runs 100% locally. No API keys, no telemetry, no data leaves your machine.
- **Terminal Native:** Built with `click` for a seamless command-line experience with rich, colored terminal output.
- **3-Step Engine (Plan ➡️ Execute ➡️ Validate):** 
  - Intelligently maps your local workspace.
  - Plans tasks by determining which files to create or modify.
  - Executes changes using a specialized LLM agent.
  - Validates output (e.g., Python AST parsing, JSON linting) before committing to disk.
- **Safe I/O:** Strict path validation ensures hidden files like `.git` or `.env` are never modified maliciously.
- **Ollama Integration:** Plug-and-play support for [Ollama](https://ollama.com/), working seamlessly with models like `llama3`, `mistral`, `codellama`, etc.

---

## 🏗️ Architecture

LocalOrchestrator is structured into a modular engine to keep stateless LLM generation isolated from file system operations.

```mermaid
graph TD
    User([User CLI Prompt]) --> Main[main.py: CLI Router]
    Main --> Engine[Engine.run]
    
    subgraph Orchestrator Engine
        Engine --> Plan[1. Plan Tasks]
        Engine --> Exec[2. Execute Task]
        Engine --> Val[3. Validate Task]
    end
    
    Plan -.-> Workspace[(Local Workspace)]
    Exec -.-> Workspace
    Val --> |On Success| Workspace
    
    Plan <--> |Generate JSON| Client[Ollama API Client]
    Exec <--> |Generate Code| Client
    Client <--> Ollama[(Local Ollama Daemon)]
```

### Components
- `main.py`: The `click`-based entry point.
- `client.py`: A stateless loopback wrapper for the Ollama HTTP API (`/api/generate` and `/api/chat`).
- `workspace.py`: Context management. Reads file structures and safeguards disk writes.
- `engine.py`: The heart of the orchestrator. Loops through the Planning, Execution, and Validation phases.

---

## 🚀 Prerequisites

To use LocalOrchestrator, you need:
1. **Python 3.10 or higher**.
2. **Ollama**: Must be installed and running locally.
   - [Download Ollama here](https://ollama.com/).
   - Start the daemon (usually runs on `http://localhost:11434`).
   - Pull your preferred model (e.g., `ollama pull llama3`).

---

## 📦 Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/local-orchestrator.git
   cd local-orchestrator
   ```

2. **(Optional) Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 🎮 Usage Guide

Use the `run` command to point the orchestrator at any local directory and give it a prompt.

### Basic Usage
```bash
python main.py run "Refactor the authentication logic in auth.py to use async/await" --dir ../my_project
```

### Advanced Usage
You can override the target directory, specify a different Ollama model, or change the Ollama endpoint if running it on a separate local network device.

```bash
python main.py run "Create a FastAPI web server with a health check" \
    --dir ./new_project \
    --model codellama \
    --url http://192.168.1.100:11434
```

### Options Reference
- `prompt` (Argument): The instruction for the AI (e.g. "Create unit tests for engine.py").
- `--dir`, `-d` (Option): The target directory to analyze and modify. Defaults to current directory (`.`).
- `--model`, `-m` (Option): The local Ollama model to use. Defaults to `llama3`.
- `--url`, `-u` (Option): The Ollama API base URL. Defaults to `http://localhost:11434`.

---

## 🛠️ Troubleshooting

- **Error: Local Ollama daemon is not reachable**
  Ensure the Ollama app is running on your machine. You can test it by visiting `http://localhost:11434` in your browser.
  
- **Failed to parse planning response**
  Sometimes the LLM fails to output strict JSON. If this happens, try running the command again, or use a larger/more capable model like `llama3:70b`.

- **Validation failed for file.py**
  The engine uses strict validation (like AST parsing for Python). If the generated code is syntactically invalid, it will refuse to save. The CLI will output the error and skip the write phase.

---

## 🤝 Contributing

Contributions are welcome! If you'd like to improve the orchestration engine, add new file validators (e.g., `yaml`, `toml`, `ts`), or enhance the workspace safeguards:
1. Fork the repo.
2. Create a feature branch.
3. Submit a Pull Request.

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.
