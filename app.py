import os
import logging
from flask import Flask, redirect, url_for
from werkzeug.middleware.proxy_fix import ProxyFix
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging early
logging.basicConfig(level=logging.DEBUG)

# Create the Flask app FIRST (so decorators can reference it)
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-fallback-key-replace-in-production")

# If behind a proxy (e.g., nginx/Heroku), keep this for correct URL generation
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Import and register blueprints AFTER app is created
from rag.rag_routes import rag_bp  # noqa: E402
app.register_blueprint(rag_bp, url_prefix="/rag")

# Optional: make root path land on the RAG UI
@app.route("/")
def index():
    return redirect(url_for("rag.home"))

# Silence favicon 404s (harmless but noisy)
@app.route("/favicon.ico")
def favicon():
    return "", 204

# Import other non-blueprint routes if you have them (kept as-is)
try:
    from routes import *  # noqa: F401,F403
except Exception as e:
    # If you don't actually have a routes.py, this prevents crashes
    app.logger.debug("No additional routes.py loaded: %s", e)
