# JewelAI Android App

The current Android-ready path is a PWA install or a Trusted Web Activity wrapper. This keeps one codebase for web and Android while the backend remains Flask + local Ollama.

## Test As Android-Style PWA

1. Run the backend:

   ```bash
   cd "/Users/vishantpatel/Desktop/ai-jewelry-generator/backend"
   source .venv/bin/activate
   python -m app.main
   ```

2. Open on Android Chrome:

   ```text
   http://YOUR-COMPUTER-LAN-IP:5050
   ```

3. Use Chrome menu -> Add to Home screen.

## Play Store Later

When the web app is hosted on HTTPS, wrap it with Bubblewrap or a Trusted Web Activity. The app needs:

- `manifest.webmanifest`
- HTTPS hosting
- Android package name
- App icons
- Digital Asset Links for Play Store release

Keep the backend URL configurable before production because Android phones cannot call your computer's `localhost`.
