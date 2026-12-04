# PIDGIN AI

A Nigerian Pidgin + English AI chat application powered by the Groq API.

## Features

- Flask backend; HTML, CSS and JavaScript frontend
- Groq-powered chat with a reliability-focused system prompt
- Conversation context sent with each request
- Browser-local conversation history
- Light and dark themes
- Responsive layout
- API-key protection: the key stays on the server
- Basic automated tests

## Requirements

- Python 3.10 or newer
- A Groq API key
- Internet connection for API requests

## Setup on Kali Linux / Linux

```bash
cd pidgin-ai
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` in VS Code and replace `your_groq_api_key_here` with your own key. Never share the key or commit `.env` to GitHub.

```bash
python run.py
```

Open http://127.0.0.1:5000 in your browser.

## Setup on Windows PowerShell

```powershell
cd pidgin-ai
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env`, then run:

```powershell
py run.py
```

Open http://127.0.0.1:5000.

## Configure the model

Set `GROQ_MODEL` in `.env` to a model currently available to your Groq account. Model availability can change; if the default is unavailable, choose a supported chat model from your Groq console.

## Run tests

```bash
pip install pytest
python -m pytest -q
```

Tests cover application routes and input validation. They do not call the live Groq API.

## Important notes

- AI responses can still be wrong. Verify important information.
- Search and source verification are not included in this first version; they are planned as a separate feature.
- Chat history is stored in this browser's local storage. It is not synced between devices.
- The development server is for local testing, not public production hosting.
- For production, disable debug mode, use a production WSGI server, configure HTTPS, set a strong secret key, and add appropriate authentication and abuse protection.
