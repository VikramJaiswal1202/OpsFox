import os
import random
import requests
from flask import Flask, render_template

from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

@app.route("/")
def index():
    force_error = os.getenv("FORCE_ERROR", "false").lower() == "true"
    
    # 50% chance to error out if FORCE_ERROR is enabled
    if force_error and random.random() < 0.5:
        # Simulate an internal server error
        return "Internal Server Error (Simulated Chaos)", 500

    try:
        response = requests.get(f"{BACKEND_URL}/", timeout=10)
        
        # If the backend fails, pass the failure along
        if response.status_code >= 500:
            return f"Backend Error: {response.text}", 502
            
        data = response.json()
        status = "healthy"
    except Exception as e:
        status = "unreachable"
        data = {"error": str(e)}

    return render_template("index.html", status=status, data=data)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
