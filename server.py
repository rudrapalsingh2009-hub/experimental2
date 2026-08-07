from __future__ import annotations
from waitress import serve
from app import app

if __name__ == "__main__":
    serve(app, host=app.config["HTTP_HOST"], port=app.config["HTTP_PORT"])
