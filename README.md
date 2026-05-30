## JewelAI Studio

Premium AI jewelry design platform with a modern FastAPI backend and React/Tailwind frontend.

**Stack:** Python + FastAPI (backend) · React + Tailwind + Three.js (frontend)

### Features
- Text prompt → **photoreal** + **sketch** concept images
- Text LLM via local **Ollama/Llama** or free **Pollinations** text API
- Jewelry seller Q&A chat powered by the selected free LLM provider
- Guided customization questions for future store inventory matching
- Free Pollinations image generation
- Android-ready installable PWA shell
- Ring size with **US / UK / EU / mm** conversions
- **PDF design brief** download

---

## Quick start

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --app-dir . --reload --host 127.0.0.1 --port 5050
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

- Backend API: `http://localhost:5050`
- Frontend: `http://localhost:4173`
- Health: `http://localhost:5050/health`

### Enable local Llama with Ollama

1. Install Ollama from [https://ollama.com](https://ollama.com).
2. Pull the default model:

   ```bash
   ollama pull llama3.2
   ```

3. Keep `AI_PROVIDER=ollama` in `backend/.env`.
4. Restart the server.
5. `/health` should show `"llmProvider": "ollama"` and `"ollamaModelAvailable": true`.

---

## Project structure

```
ai-jewelry-generator/
├── backend/
│   ├── docs/LLM_SETUP.md
│   ├── requirements.txt
│   └── app/
│       ├── main.py
│       └── lib/
│           ├── config.py
│           ├── llm_client.py
│           ├── image_gen.py
│           ├── llm_ollama.py
│           ├── llm_providers.py
│           ├── design_spec.py
│           ├── ring_size.py
│           ├── mock_image_gen.py
│           └── pdf_brief.py
└── widget/
    └── demo.html
└── frontend/
    ├── index.html
    └── src/
        ├── App.tsx
        └── components/
            └── Preview3D.tsx
```

---

## API endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | Server status + AI provider info |
| POST | `/api/ai/chat` | Conversational jewelry assistant |
| POST | `/api/ai/generate` | Generate design spec and imagery |
| POST | `/api/ai/price` | Estimate pricing for a design spec |
| POST | `/api/ai/export-pdf` | Export a PDF design brief |
| POST | `/api/ai/save-design` | Save a design record |
| GET | `/api/ai/history` | Fetch saved designs |
| POST | `/api/ai/order` | Create an order record |

---

## Environment variables

See `backend/.env.example`. Main ones:

- `AI_PROVIDER` — `ollama`, `pollinations`, or `mock`
- `OLLAMA_BASE_URL` — default `http://localhost:11434`
- `OLLAMA_MODEL` — default `llama3.2`
- `POLLINATIONS_BASE_URL` — default `https://gen.pollinations.ai`
- `POLLINATIONS_API_KEY` — optional free Pollinations API key
- `IMAGE_PROVIDER` — `auto` | `pollinations` | `mock`

---

## Next steps

1. Deploy backend (Railway, Render, VPS).
2. Wire WooCommerce catalog tools.
3. Embed widget on WordPress.
