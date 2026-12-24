import os
import logging
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

app = Flask(__name__)

VERSION = os.getenv("APP_VERSION", "1.0.0")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger("greengrid")

facilities = [
    {
        "name": "Coimbatore Solar Park",
        "generation": 480,
        "target": 500,
        "status": "Operational"
    },
    {
        "name": "Madurai Solar Park",
        "generation": 210,
        "target": 350,
        "status": "Warning"
    },
    {
        "name": "Tirunelveli Solar Park",
        "generation": 0,
        "target": 400,
        "status": "Offline"
    }
]


def get_summary():
    return {
        "total_facilities": len(facilities),
        "total_generation": sum(
            plant["generation"] for plant in facilities
        ),
        "offline_facilities": sum(
            plant["status"] == "Offline"
            for plant in facilities
        )
    }


@app.before_request
def log_request():
    logger.info(
        "Request: %s %s",
        request.method,
        request.path
    )


@app.route("/")
def dashboard():
    return render_template(
        "index.html",
        facilities=facilities,
        summary=get_summary(),
        version=VERSION
    )


@app.route("/api/facilities")
def facility_data():
    return jsonify(facilities)


@app.route("/api/summary")
def summary():
    return jsonify(get_summary())


@app.route("/health")
def health():
    if os.getenv("SIMULATE_FAILURE") == "true":
        logger.error("Application health check failed")
        return jsonify({
            "status": "unhealthy",
            "version": VERSION
        }), 503

    return jsonify({
        "status": "healthy",
        "version": VERSION
    }), 200


@app.errorhandler(Exception)
def handle_error(error):
    if isinstance(error, HTTPException):
        return error

    logger.exception("Unhandled application error")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000
    )
