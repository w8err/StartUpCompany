from flask import Flask, jsonify, request, render_template
from game import GameState

app = Flask(__name__)
gs = GameState()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/state")
def get_state():
    return jsonify({
        **gs.to_dict(),
        "project_pool":  gs.pool_manager.project_pool,
        "hire_pool":     gs.pool_manager.hire_pool,
        "active_events": gs.event_engine.get_active(),
        "ipo_target":    gs.company.ipo_target_value,
    })


@app.route("/api/advance", methods=["POST"])
def advance():
    result = gs.advance_week()
    result["project_pool"]  = gs.pool_manager.project_pool
    result["hire_pool"]     = gs.pool_manager.hire_pool
    result["active_events"] = gs.event_engine.get_active()
    result["ipo_target"]    = gs.company.ipo_target_value
    return jsonify(result)


@app.route("/api/action", methods=["POST"])
def action():
    data = request.json
    result = gs.perform_action(data["action_type"], data.get("params", {}))
    return jsonify(result)


@app.route("/api/set-company-name", methods=["POST"])
def set_company_name():
    data = request.json
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"success": False, "message": "이름을 입력하세요"})
    gs.company.company_name = name
    return jsonify({"success": True})


@app.route("/api/event/resolve", methods=["POST"])
def resolve_event():
    data = request.json
    result = gs.resolve_event(data["instance_id"], data["choice_id"])
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
