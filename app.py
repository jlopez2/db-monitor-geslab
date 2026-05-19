import os
import time
from flask import Flask, render_template, jsonify, request
import psycopg2
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

slow_delay = 0.0  # seconds of artificial delay

DB_CONFIG = {
    "dbname": "perfdb",
    "user": "user",
    "password": "pass",
    "host": "db",
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/latency')
def get_latency():
    global slow_delay
    start = time.perf_counter()
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        # Slow down DB if WHOA was pressed
        if slow_delay > 0:
            cur.execute("SELECT pg_sleep(%s);", (slow_delay,))
        cur.execute("SELECT 1;")
        cur.close()
        conn.close()
        latency_ms = (time.perf_counter() - start) * 1000
        return jsonify({"latency": round(latency_ms, 2)})
    except Exception as e:
        logger.error(f"DB error: {e}")
        return jsonify({"latency": 9999}), 500

@app.route('/api/whoa', methods=['POST'])
def whoa():
    global slow_delay
    slow_delay = 2.0  # 2-second delay on every future query
    logger.warning("*** DATABASE IS RUNNING SLOW! *** (WHOA button triggered)")
    print("WHOA! Database is running slow - log message recorded.")
    return jsonify({"status": "slowed", "delay": slow_delay})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
