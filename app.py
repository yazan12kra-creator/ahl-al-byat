import json
import os
from datetime import datetime
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "seed.json")


def load_data() -> dict:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(payload: dict) -> None:
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def normalize_name(name: str) -> str:
    return " ".join((name or "").strip().replace("ة", "ه").replace("ى", "ي").split())


@app.route("/")
def index():
    data = load_data()
    return render_template("index.html", data=data)


@app.route("/api/student-check")
def student_check():
    section = (request.args.get("section") or "A").upper()
    name = request.args.get("name") or ""
    data = load_data()
    roster = data["students"].get(section, [])
    norm = normalize_name(name)
    found = any(normalize_name(s) == norm for s in roster) if norm else False
    return jsonify({
        "found": found,
        "section": section,
        "message": "تم العثور على اسمك في الشعبة." if found else data["note_missing_student"],
        "schedule": data["schedule"].get(section, []),
        "materials": data["materials"],
        "guides": data["guides"],
        "exams": data["exams"],
        "research": data["research"],
        "assignments": [a for a in data["assignments"] if a["section"] == section],
    })


@app.route("/api/heatmap", methods=["POST"])
def heatmap():
    body = request.get_json(force=True) or {}
    topic = (body.get("topic") or "فقرة غير محددة").strip()
    page = int(body.get("page") or 1)
    data = load_data()
    item = next((x for x in data["heatmap"] if x["topic"] == topic and x["page"] == page), None)
    if item:
        item["votes"] += 1
    else:
        data["heatmap"].append({"topic": topic, "page": page, "votes": 1, "at": datetime.utcnow().isoformat()})
    save_data(data)
    return jsonify({"ok": True, "heatmap": data["heatmap"]})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
