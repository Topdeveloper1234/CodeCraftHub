"""CodeCraftHub: a simple learning tracker REST API built with Flask.

Courses are stored in a local JSON file (courses.json). No database or
authentication is required.
"""
import json
import os
from datetime import datetime

from flask import Flask, jsonify, request

app = Flask(__name__)

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "courses.json")
VALID_STATUSES = ["Not Started", "In Progress", "Completed"]
REQUIRED_FIELDS = ["name", "description", "target_date", "status"]


def init_data_file():
    """Create courses.json with an empty list if it does not exist yet."""
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)


def load_courses():
    """Read all courses from the JSON file."""
    init_data_file()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        raise RuntimeError(f"Could not read data file: {exc}") from exc


def save_courses(courses):
    """Write all courses to the JSON file."""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(courses, f, indent=2)
    except OSError as exc:
        raise RuntimeError(f"Could not write data file: {exc}") from exc


def next_id(courses):
    """Return the next auto-increment id, starting at 1."""
    return max((c["id"] for c in courses), default=0) + 1


def validate_course(data, partial=False):
    """Validate course input. Returns an error message or None."""
    if not isinstance(data, dict):
        return "Request body must be a JSON object"
    if not partial:
        missing = [f for f in REQUIRED_FIELDS if not str(data.get(f, "")).strip()]
        if missing:
            return f"Missing required fields: {', '.join(missing)}"
    if "status" in data and data["status"] not in VALID_STATUSES:
        return f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}"
    if "target_date" in data:
        try:
            datetime.strptime(data["target_date"], "%Y-%m-%d")
        except (TypeError, ValueError):
            return "Invalid target_date. Use the format YYYY-MM-DD"
    return None


def find_course(courses, course_id):
    """Return the course with the given id, or None."""
    return next((c for c in courses if c["id"] == course_id), None)


@app.errorhandler(RuntimeError)
def handle_file_error(exc):
    return jsonify({"error": str(exc)}), 500


@app.route("/api/courses", methods=["POST"])
def add_course():
    data = request.get_json(silent=True)
    error = validate_course(data)
    if error:
        return jsonify({"error": error}), 400
    courses = load_courses()
    course = {
        "id": next_id(courses),
        "name": data["name"].strip(),
        "description": data["description"].strip(),
        "target_date": data["target_date"],
        "status": data["status"],
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    courses.append(course)
    save_courses(courses)
    return jsonify(course), 201


@app.route("/api/courses", methods=["GET"])
def get_courses():
    return jsonify(load_courses()), 200


@app.route("/api/courses/stats", methods=["GET"])
def get_stats():
    courses = load_courses()
    by_status = {status: 0 for status in VALID_STATUSES}
    for course in courses:
        by_status[course["status"]] = by_status.get(course["status"], 0) + 1
    return jsonify({"total_courses": len(courses), "by_status": by_status}), 200


@app.route("/api/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    course = find_course(load_courses(), course_id)
    if course is None:
        return jsonify({"error": f"Course with id {course_id} not found"}), 404
    return jsonify(course), 200


@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    data = request.get_json(silent=True)
    error = validate_course(data, partial=True)
    if error:
        return jsonify({"error": error}), 400
    courses = load_courses()
    course = find_course(courses, course_id)
    if course is None:
        return jsonify({"error": f"Course with id {course_id} not found"}), 404
    for field in REQUIRED_FIELDS:
        if field in data:
            value = data[field]
            course[field] = value.strip() if isinstance(value, str) else value
    save_courses(courses)
    return jsonify(course), 200


@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    courses = load_courses()
    course = find_course(courses, course_id)
    if course is None:
        return jsonify({"error": f"Course with id {course_id} not found"}), 404
    courses.remove(course)
    save_courses(courses)
    return jsonify({"message": f"Course {course_id} deleted successfully"}), 200


if __name__ == "__main__":
    init_data_file()
    app.run(host="0.0.0.0", port=5000, debug=True)
