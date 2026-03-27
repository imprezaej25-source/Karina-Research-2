#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, os, json, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from flask import Flask, Response, jsonify
from flask_cors import CORS

def _read_html():
    path = os.path.join(ROOT, "templates", "index.html")
    with open(path, encoding="utf-8") as f:
        return f.read()

def _load_config():
    path = os.path.join(ROOT, "config.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)

app = Flask(__name__)
CORS(app)

@app.route("/")
def index():
    try:
        return Response(_read_html(), mimetype="text/html")
    except Exception as e:
        return Response(f"<pre>Error: {e}\nROOT={ROOT}\n{traceback.format_exc()}</pre>", status=500)

@app.route("/api/config")
def get_config():
    try:
        return jsonify(_load_config())
    except Exception as e:
        return jsonify({"error": str(e), "root": ROOT}), 500

@app.route("/api/debug")
def debug():
    try:
        files = []
        for dp, dn, fn in os.walk(ROOT):
            for f in fn:
                files.append(os.path.relpath(os.path.join(dp, f), ROOT))
        return jsonify({"root": ROOT, "files": sorted(files), "sys_path": sys.path[:5]})
    except Exception as e:
        return jsonify({"error": str(e)})

try:
    cfg = _load_config()
    mods = cfg.get("modules", {})
    def _on(*keys):
        return any(mods.get(k, {}).get("enabled", True) for k in keys)

    if _on("financials","exec_summary","charts","dupont","dcf_valuation",
           "pe_valuation","scenario_analysis","risk_analysis","catalyst_timeline",
           "recommendation","peers_comparison","thesis","forecast_slider"):
        from modules.financials import bp as fin_bp
        app.register_blueprint(fin_bp)

    if _on("technical_analysis","smart_money"):
        from modules.technical import bp as tech_bp
        app.register_blueprint(tech_bp)

except Exception as boot_err:
    BOOT_ERROR = traceback.format_exc()
    @app.route("/api/boot-error")
    def boot_error():
        return jsonify({"error": str(boot_err), "trace": BOOT_ERROR}), 500

handler = app
