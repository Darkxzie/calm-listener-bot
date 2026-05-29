# Calm Listener Bot

OpenRouter-powered Streamlit chatbot with a calm, therapist-style emotional support voice.

## Run

```bash
pip install -r requirements.txt
set OPENROUTER_API_KEY=your_key_here
# optional
set OPENROUTER_MODEL=deepseek/deepseek-r1-0528:free
streamlit run app.py
```

## What It Does

- Uses OpenRouter for live responses
- Keeps a calm, validating, reflective support style
- Escalates to urgent safety language for crisis-style messages
- Keeps chat history in the Streamlit session
- Requires `OPENROUTER_API_KEY`
