import os
import logging

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException
from prometheus_client import Gauge, generate_latest, CONTENT_TYPE_LATEST


# ----------------------------------------
# Flask Application
# ----------------------------------------

app = Flask(__name__)

VERSION = os.getenv("APP_VERSION", "1.0.0")


# ----------------------------------------
# Logging Configuration
# ----------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger("greengrid")


# ----------------------------------------
# Solar Facility Data
# ----------------------------------------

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


# ----------------------------------------
# Prometheus Metrics
# ----------------------------------------

generation_gauge = Gauge(
    "greengrid_generation_kw",
    "Current solar generation in kilowatts",
    ["facility"]
)

facility_status_gauge = Gauge(
    "greengrid_facility_operational",
    "Facility operational status: 1 operational, 0 otherwise",
    ["facility"]
)

total_generation_gauge = Gauge(
    "greengrid_total_generation_kw",
    "Total solar electricity generation in kilowatts"
)

offline_facilities_gauge = Gauge(
    "greengrid_offline_facilities",
    "Number of offline solar facilities"
)


# ----------------------------------------
# Calculate Dashboard Summary
# ----------------------------------------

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


# ----------------------------------------
# Request Logging
# ----------------------------------------

@app.before_request
def log_request():
    logger.info(
        "Request: %s %s",
        request.method,
        request.path
    )


# ----------------------------------------
# Dashboard
# ----------------------------------------

@app.route("/")
def dashboard():
    return render_template(
        "index.html",
        facilities=facilities,
        summary=get_summary(),
        version=VERSION
    )


# ----------------------------------------
# Facility API
# ----------------------------------------

@app.route("/api/facilities")
def facility_data():
    return jsonify(facilities)


# ----------------------------------------
# Summary API
# ----------------------------------------

@app.route("/api/summary")
def summary():
    return jsonify(get_summary())


# ----------------------------------------
# Health Check
# ----------------------------------------

@app.route("/health")
def health():

    if os.getenv("SIMULATE_FAILURE") == "true":

        logger.error(
            "Application health check failed"
        )

        return jsonify({
            "status": "unhealthy",
            "version": VERSION
        }), 503

    return jsonify({
        "status": "healthy",
        "version": VERSION
    }), 200


# ----------------------------------------
# Prometheus Metrics Endpoint
# ----------------------------------------

@app.route("/metrics")
def metrics():

    for plant in facilities:

        generation_gauge.labels(
            facility=plant["name"]
        ).set(
            plant["generation"]
        )

        facility_status_gauge.labels(
            facility=plant["name"]
        ).set(
            1 if plant["status"] == "Operational" else 0
        )

    summary_data = get_summary()

    total_generation_gauge.set(
        summary_data["total_generation"]
    )

    offline_facilities_gauge.set(
        summary_data["offline_facilities"]
    )

    return generate_latest(), 200, {
        "Content-Type": CONTENT_TYPE_LATEST
    }


# ----------------------------------------
# Error Handling
# ----------------------------------------

@app.errorhandler(Exception)
def handle_error(error):

    if isinstance(error, HTTPException):
        return error

    logger.exception(
        "Unhandled application error"
    )

    return jsonify({
        "error": "Internal server error"
    }), 500


# ----------------------------------------
# Start Flask Application
# ----------------------------------------

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000
    )