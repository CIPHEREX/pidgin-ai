import os
from flask import Flask
from dotenv import load_dotenv

def create_app(test_config=None):
    load_dotenv(".env.development.local")
    load_dotenv()
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("FLASK_SECRET_KEY", "dev-only-change-this"),
        GROQ_API_KEY=os.getenv("GROQ_API_KEY", ""),
        GROQ_MODEL=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        MAX_CONTENT_LENGTH=64 * 1024,
        MAX_HISTORY_MESSAGES=20,
    )
    if test_config:
        app.config.update(test_config)

    from .routes import bp
    app.register_blueprint(bp)
    return app
