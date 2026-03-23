# app.py
from flask import Flask, request, jsonify, render_template
import os
from fake_gpio_controller import button_queue, light_led, turn_off_leds

template_path = os.path.join(os.path.dirname(__file__), "..", "WebsiteCode", "templates")
static_path = os.path.join(os.path.dirname(__file__), "..", "WebsiteCode", "static")

app = Flask(__name__, template_folder=template_path, static_folder=static_path)

# --- Quiz state lives here, in Flask's process ---
quiz_state = {
    "current_index": 0,
    "waiting_for_answer": False,
    "last_result": None
}

questions = [
    {
        "question": "Capital of France?",
        "answers": ["Berlin", "Paris", "Madrid", "Rome"],
        "explanation": "Paris is the capital of France.",
        "correct": 1
    },
    {
        "question": "5 + 5 = ?",
        "answers": ["10", "12", "15", "20"],
        "explanation": "5 + 5 = 10",
        "correct": 0
    }
]

@app.route("/")
def home():
    return render_template("Website-Homepage.html")

@app.route("/quizPage")
def quiz():
    return render_template("Website-Quiz.html")

@app.route("/getQuizData")
def get_quiz_data():
    return jsonify([{"id": "quiz1", "name": "Sample Quiz 1"}])

@app.route("/getQuiz/<quiz_id>")
def get_quiz(quiz_id):
    return jsonify({"questions": questions})

# Browser button press → goes into shared queue AND prints to terminal
@app.route("/press", methods=["POST"])
def press():
    data = request.get_json()
    button = data.get("button")

    print(f"[BUTTON PRESSED] {button}")  # ← you should now see this in terminal

    color_map = ["green", "yellow", "red", "blue"]
    idx = quiz_state["current_index"]

    if idx < len(questions):
        correct_index = questions[idx]["correct"]
        pressed_index = color_map.index(button) if button in color_map else -1
        is_correct = pressed_index == correct_index

        print(f"[RESULT] {'CORRECT' if is_correct else 'WRONG'} — expected index {correct_index}, got {button}")

        light_led(button)
        quiz_state["last_result"] = {
            "button": button,
            "correct": is_correct,
            "question_index": idx
        }
        quiz_state["current_index"] += 1

    return jsonify({"status": "ok", "result": quiz_state["last_result"]})

if __name__ == "__main__":
    app.run(debug=True)


