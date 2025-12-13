# TDS Project 2: Autonomous Quiz Agent

**Author:** Kartikey  
**Contact:** 22f1001583@ds.study.iitm.ac.in

## Overview

This project implements an autonomous AI agent capable of solving a multi-stage data science quiz. Built with **FastAPI**, **LangGraph**, and **Google Gemini**, the agent navigates through a series of web-based tasks, performing actions such as:

- **Web Scrapping:** Reading task instructions and data from URLs.
- **Data Processing:** Downloading and analyzing CSV, JSON, PDF, image, and audio files.
- **Code Execution:** Writing and executing Python code in a secure REPL environment to solve logic puzzles, data transformations, and mathematical problems.
- **API Interaction:** Submitting answers to a verification server and handling dynamic responses.

## Architecture

The system is designed as a reactive agentic workflow:

1.  **FastAPI Backend:** Serves as the entry point, exposing endpoints (`/run`, `/solve`) to trigger the agent.
2.  **LangGraph State Machine:** Orchestrates the agent's decision-making process. It models the workflow as a graph where the agent iterates between:
    - **Reasoning:** Using the LLM (Gemini 2.0 Flash / 3.0 Pro) to understand the current state and decide on the next action.
    - **Tool Execution:** Performing concrete tasks like `read_url`, `download_file`, or running Python code via `python_repl`.
3.  **Tool-Use Capabilities:**
    - **Python REPL:** The core problem-solving tool. The agent generates and executes Python scripts to handle data tasks (Pandas, NumPy, Pillow, PyDub, etc.).
    - **File Handling:** Downloads assets locally to process them.
4.  **Containerization:** The application is Dockerized for easy deployment, specifically optimized for **Hugging Face Spaces** (User 1000, Port 7860).

## Installation

### Local Setup

1.  **Clone the repository:**

    ```bash
    git clone <repository_url>
    cd project2
    ```

2.  **Create a virtual environment:**

    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

3.  **Install dependencies:**

    ```bash
    pip install -r requirements.txt
    playwright install chromium
    ```

4.  **Environment Configuration:**
    Create a `.env` file in the root directory:
    ```env
    GEMINI_API_KEY=<your_gemini_api_key>
    QUIZ_SECRET=<your_quiz_secret>
    EMAIL=<your_email>
    ```

### Running the Agent

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

Trigger the agent via `curl`:

```bash
curl -X POST "http://localhost:8000/solve" \
     -H "Content-Type: application/json" \
     -d '{
           "email": "<your_email>",
           "secret": "<your_quiz_secret>",
           "url": "https://tds-llm-analysis.s-anand.net/project2"
         }'
```

## Deployment

The project includes a `Dockerfile` configured for **Hugging Face Spaces**.

1.  Create a new Space on Hugging Face (SDK: Docker).
2.  Upload the code.
3.  Set the `GEMINI_API_KEY`, `QUIZ_SECRET`, and `EMAIL` in the Space's **Settings > Variables and Secrets**.

## Key Libraries

- **FastAPI:** Web framework.
- **LangChain / LangGraph:** Agent orchestration and state management.
- **Google Generative AI:** LLM provider.
- **Pandas/NumPy/Scipy:** Data analysis.
- **Pillow/PyDub/PyPDF2:** Multi-modal file processing.

## License

MIT License

Copyright (c) 2025 Kartikey

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
