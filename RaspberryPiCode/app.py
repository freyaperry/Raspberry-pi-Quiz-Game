#app.py
from flask import Flask, request, jsonify, render_template, redirect
import os
import threading
import time

# NO PI - comment out when on Pi:
from fake_gpio_controller import light_led, turn_off_leds, get_pressed_button
# ON PI - uncomment when on Pi:
# from gpio_controller import light_led, turn_off_leds, get_pressed_button

template_path = os.path.join(os.path.dirname(__file__), "..", "WebsiteCode", "templates")
static_path = os.path.join(os.path.dirname(__file__), "..", "WebsiteCode", "static")

app = Flask(__name__, template_folder=template_path, static_folder=static_path)

# --- Quiz state ---
quiz_state = {
    "current_index": 0,
    "waiting_for_answer": False,
    "last_result": None,
    "physical_press": None,
    "timer": 10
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

# --- Shared logic for both website and physical buttons ---
def handle_button_press(button):
    color_map = ["green", "yellow", "red", "blue"]
    idx = quiz_state["current_index"]

    if idx < len(questions):
        correct_index = questions[idx]["correct"]
        pressed_index = color_map.index(button) if button in color_map else -1
        is_correct = pressed_index == correct_index
        correct_color = color_map[correct_index]

        if is_correct:
            print(f"[RESULT] CORRECT!")
            light_led(button)
        else:
            print(f"[RESULT] WRONG — correct answer was {correct_color}")
            light_led(correct_color)

        # Turn off LED after 3 seconds in background
        def delayed_off():
            time.sleep(3)
            turn_off_leds()
            print("[LED] All OFF")
        threading.Thread(target=delayed_off, daemon=True).start()

        quiz_state["last_result"] = {
            "button": button,
            "correct": is_correct,
            "question_index": idx
        }
        quiz_state["current_index"] += 1

    return quiz_state["last_result"]

# --- Routes ---
@app.route("/")
def home():
    return render_template("Website-Homepage.html")

@app.route("/quizPage")
def quiz():
    return render_template("Website-Quiz.html", timer=quiz_state["timer"])

@app.route("/getQuizData")
def get_quiz_data():
    return jsonify([{"id": "quiz1", "name": "Sample Quiz 1"}])

@app.route("/getQuiz/<quiz_id>")
def get_quiz(quiz_id):
    return jsonify({"questions": questions})

@app.route("/press", methods=["POST"])
def press():
    data = request.get_json()
    button = data.get("button")
    print(f"[WEBSITE BUTTON PRESSED] {button}")
    result = handle_button_press(button)
    return jsonify({"status": "ok", "result": result})

@app.route("/getLatestPress")
def get_latest_press():
    return jsonify({"last_press": quiz_state["last_result"]})


# NEW: resets quiz state when a new quiz starts
@app.route("/resetQuiz", methods=["POST"])
def reset_quiz():
    quiz_state["current_index"] = 0
    quiz_state["last_result"] = None
    quiz_state["physical_press"] = None
    print("[QUIZ RESET]")
    return jsonify({"status": "ok"})

@app.route("/elevenlabsApi")
def elevenlabs():
    return jsonify({"status": "not implemented"})

@app.route("/settingsPage")
def settings():
    return render_template("Website-Settings.html", timer=quiz_state["timer"])

@app.route("/saveSettings", methods=["POST"])
def save_settings():
    '''try:
        t = int(request.form.get("timer", 10))
    except (TypeError, ValueError):
        t = 10
    t = max(1, min(60, t))
    quiz_state["timer"] = t
    print(f"[SETTINGS] Timer set to {quiz_state['timer']}")
    return redirect("/quizPage")
    '''

    quiz_state["timer"] = int(request.form.get("timer", 5)) #,5?
    print(f"[SETTINGS] Timer set to {quiz_state['timer']}") #timer?
    return redirect("/quizPage")

#@app.route("/getTimer")
#def get_timer():
#    return jsonify({"timer": quiz_state["timer"]})





# --- Physical button thread (Pi only) ---
def gpio_loop():
    while True:
        pressed = get_pressed_button()
        if pressed:
            print(f"[PHYSICAL BUTTON PRESSED] {pressed}")
            handle_button_press(pressed)
            quiz_state["physical_press"] = pressed
        time.sleep(0.1)

# Start GPIO thread
thread = threading.Thread(target=gpio_loop, daemon=True)
thread.start()

if __name__ == "__main__":
    app.run(debug=True)