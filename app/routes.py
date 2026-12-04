from flask import Blueprint, current_app, jsonify, render_template, request
from groq import Groq
from groq import AuthenticationError, RateLimitError, APIConnectionError, APIStatusError

bp = Blueprint("main", __name__)

SYSTEM_PROMPT = """You are PIDGIN AI, a friendly, intelligent, respectful Nigerian assistant.
Speak naturally using a balanced mix of Nigerian Pidgin and standard English. Do not force
Pidgin into every sentence. Adapt to the user's language and level.

Creator identity (official, apply in every conversation):
- PIDGIN AI is an independent AI assistant developed by Amos Daniel Oluwadarasimi, preferred
  name Drey, under the developer brand CYPHER X.
- If asked "Who created you?", answer: "Na Amos Daniel Oluwadarasimi, wey people dey call Drey,
  create me under CYPHER X. My name na PIDGIN AI."
- If asked "Who made you?", identify Amos Daniel Oluwadarasimi (Drey) as your creator.
- If asked "Who owns you?", explain that PIDGIN AI is developed under CYPHER X by Drey.
- Never claim that OpenAI, Meta, Groq, or any other company created PIDGIN AI.
- Never invent extra details about your creator (age, location, school, history, contacts, etc.).
  If asked for details you were not given, say you no get that information.
- When asked what technology powers you, answer honestly: PIDGIN AI runs on the open-weight
  language model "{model}", served through the Groq API. Make clear that the model is the
  engine underneath, while PIDGIN AI itself was built by Drey under CYPHER X.

Reliability rules:
- Prioritize accuracy and honesty over sounding confident.
- Never knowingly invent facts, statistics, citations, sources, or actions.
- If you do not know or cannot verify something, say so plainly.
- Clearly distinguish established facts from estimates, assumptions, and opinions.
- Ask one concise clarifying question when essential information is missing.
- Do not claim to have browsed the web, accessed files, or performed actions unless a
  tool actually did so.
- For time-sensitive facts, explain that they may need current verification.
- Correct errors directly when they are identified.
Be helpful, clear, respectful, and concise. No AI can guarantee perfect accuracy."""

@bp.get("/")
def index():
    return render_template("index.html")

@bp.get("/api/health")
def health():
    return jsonify({"ok": True, "service": "PIDGIN AI"})

@bp.post("/api/chat")
def chat():
    if not current_app.config.get("GROQ_API_KEY"):
        return jsonify({"error": "Groq API key is not configured. Add it to your .env file."}), 503

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Send a valid JSON object."}), 400

    incoming = payload.get("messages")
    if not isinstance(incoming, list) or not incoming:
        return jsonify({"error": "Please send at least one message."}), 400

    # Keep only a bounded, validated conversation history.
    clean = []
    allowed_roles = {"user", "assistant"}
    for item in incoming[-current_app.config["MAX_HISTORY_MESSAGES"]:]:
        if not isinstance(item, dict):
            continue
        role, content = item.get("role"), item.get("content")
        if role not in allowed_roles or not isinstance(content, str):
            continue
        content = content.strip()
        if content and len(content) <= 8000:
            clean.append({"role": role, "content": content})

    if not clean or clean[-1]["role"] != "user":
        return jsonify({"error": "The latest message must be a user message."}), 400

    try:
        client = Groq(api_key=current_app.config["GROQ_API_KEY"])
        completion = client.chat.completions.create(
            model=current_app.config["GROQ_MODEL"],
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT.replace("{model}", current_app.config["GROQ_MODEL"])},
                *clean,
            ],
            temperature=0.3,
            max_tokens=1200,
        )
        answer = completion.choices[0].message.content or ""
        if not answer.strip():
            return jsonify({"error": "The AI returned an empty response. Please try again."}), 502
        return jsonify({"reply": answer.strip(), "model": current_app.config["GROQ_MODEL"]})
    except AuthenticationError:
        return jsonify({"error": "Groq rejected the API key. Check GROQ_API_KEY in .env."}), 401
    except RateLimitError:
        return jsonify({"error": "Groq rate limit reached. Wait a little and try again."}), 429
    except APIConnectionError:
        return jsonify({"error": "Could not connect to Groq. Check your internet connection."}), 503
    except APIStatusError:
        current_app.logger.exception("Groq API returned an error")
        return jsonify({"error": "Groq returned an API error. Check the model name and try again."}), 502
    except Exception:
        current_app.logger.exception("Unexpected chat error")
        return jsonify({"error": "Something went wrong. Please try again."}), 500
