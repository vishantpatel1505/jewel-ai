# Llama LLM Setup

This project is currently configured to support free text LLM providers:

- Provider: Ollama or Pollinations
- Model: `llama3.2` (Ollama)
- Cost: free local or free cloud text generation

Pollinations text can be used for free text LLM generation via the public `gen.pollinations.ai` endpoint. The project still uses Pollinations for free image generation as well.

The same local Llama model powers:

- `/generate` for jewelry design-spec understanding
- `/chat` for customer Q&A as a jewelry seller
- `/questions` for guided customization prompts

## Install Ollama

Download and install Ollama from:

```text
https://ollama.com
```

Pull the Llama model:

```bash
ollama pull llama3.2
```

If Ollama is not already running, start it:

```bash
ollama serve
```

## Backend Environment

Create the backend env file:

```bash
cd "/Users/vishantpatel/Desktop/ai-jewelry-generator/backend"
cp .env.example .env
```

Your `.env` should contain:

```env
AI_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
IMAGE_PROVIDER=auto
PORT=5050
```

## Start Backend

Run these commands from the project:

```bash
cd "/Users/vishantpatel/Desktop/ai-jewelry-generator/backend"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.main
```

Check health:

```bash
curl http://localhost:5050/health
```

Expected Llama-ready fields:

```json
{
  "llmProvider": "ollama",
  "chatModel": "llama3.2",
  "ollamaReachable": true,
  "ollamaModelAvailable": true
}
```

## Open The UI

Open the app in your browser:

```text
http://localhost:5050
```

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Llama offline | Open Ollama or run `ollama serve` |
| Model missing | Run `ollama pull llama3.2` |
| Backend offline | Run `python -m app.main` inside `backend` |
| Generation fails | Confirm `/health` shows `ollamaModelAvailable: true` |
