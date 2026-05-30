# JewelAI Studio Frontend

A modern React + Tailwind + Three.js storefront for the JewelAI jewelry design backend.

## Local setup

1. `cd frontend`
2. `npm install`
3. `npm run dev`

## Backend

Make sure the backend is running before using the frontend:

```bash
cd backend
.venv/bin/python -m uvicorn app.main:app --app-dir . --reload --host 127.0.0.1 --port 5050
```

The frontend expects the backend API at `http://localhost:5050` by default.
