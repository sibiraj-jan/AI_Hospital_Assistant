import os
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"
from app import create_app

app = create_app()

if __name__ == "__main__":
    # Get port from environment (e.g. Render/Railway) or default to 5000
    port = int(os.environ.get("PORT", 5000))
    # Run in debug mode if not in production environment
    debug_mode = os.environ.get("FLASK_ENV") != "production"
    
    app.run(host="0.0.0.0", port=port, debug=debug_mode)
