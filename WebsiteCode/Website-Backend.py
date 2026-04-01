# Flask Imports
from flask import Flask, redirect
from flask import jsonify
from flask import request
from flask import render_template as render
from flask import redirect

#File Imports
import os
import tempfile
from PyPDF2 import PdfReader

#Database Imports
import sqlite3 as sql
import json

app = Flask(__name__)

@app.route("/")
def homePage():
    return render("Website-Homepage.html")

@app.route("/quizPage")
def quizPage():
    return render("Website-Quiz.html")

settings = {
    "timer" : 60
}

# @app.route("/settings")
# def settingsPage():
#     return render("Website-Settings.html", timer=settings["timer"])

# @app.route("/saveSettings", methods=["POST"])
# def saveSettings():
#     global settings
#     timer = request.form.get("timer")
#
#     if timer:
#         settings["timer"] = int(timer)
#
#     return redirect("/settings")

@app.route("/editQuestionSets")
def editQuestionSets():
    return render("Website-Edit-Question-Sets.html")

settings = {
    "timer" : 60
}

@app.route("/settings",)
def settingsPage():
    return render("Website-Settings.html", timer=settings["timer"])

@app.route("/saveSettings", methods=["POST"])
def saveSettings():
    global settings
    timer = request.form.get("timer")

    if timer:
        settings["timer"] = int(timer)

    return redirect("/settings")




# Gemini API
from google import genai as geminiAI
from pydantic import BaseModel, Field
from typing import List

try:
    client = geminiAI.Client(api_key=os.getenv("GEMINI_API_KEY"))
except:
    print("Please Configure a Gemini API Key")


class Question(BaseModel):
    question: str = Field(description="The question being asked")
    answers: List[str] = Field(description="List of 4 answers")
    correct: int = Field(description="Index of correct answer (0-3)")
    explanation: str = Field(description="Explanation of correct answer")

class Quiz(BaseModel):
    questions: List[Question]

@app.route("/geminiApi/<string:modelSelection>",methods=["POST"])
def generateQuiz(modelSelection):
    # file validation
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    uploaded_file = request.files["file"]
    quiz_name = request.form.get("quiz_name")

    if not quiz_name:
        quiz_name = "Untitled Quiz"

    if uploaded_file.filename == "":
        return jsonify({"error": "No file uploaded"}), 400

    if not uploaded_file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files allowed"}), 400

    # file is now validated

    # temporarily store this on computer so it can be easily used by flask
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        uploaded_file.save(temp_file.name)
        temp_path = temp_file.name

    # extract text from the PDF
    reader = PdfReader(temp_path)
    pdf_text = ""
    for page in reader.pages:
        pdf_text += page.extract_text()
    os.remove(temp_path)

    prompt = f""" Extract 5 Quiz Questions from the following text alongside one correct corresponding Quiz answer and 3 incorrect Quiz answers. Provide an explanation of the correct answer. 
    Do not use phrases such as "The text states that".
    
    {pdf_text} 
"""
    response = client.models.generate_content(
        model=modelSelection,
        contents=prompt,
        config = {
            "response_mime_type": "application/json",
            "response_json_schema": Quiz.model_json_schema(),
        },
    )

    quiz = Quiz.model_validate_json(response.text)
    print(quiz)

    # Saves Question set to Database
    save_to_database(quiz_name,quiz.model_dump())

    return jsonify(quiz.model_dump())

from elevenlabs import ElevenLabs, stream
ELclient = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
@app.route("/elevenlabsApi")
def generateTTS():
    script = request.args.get("script").replace("%20", " ")
    audio = ELclient.text_to_speech.stream(text=script, voice_id="JBFqnCBsd6RMkjVDRZzb")
    stream(audio)


# DATABASE FUNCTIONS ============================================================
def get_database():
    DBcommunications = sql.connect("quiz.db")
    DBcommunications.row_factory = sql.Row
    return DBcommunications

def init_database():
    DBcommunications = get_database()
    DBcommunications.execute("""
        CREATE TABLE IF NOT EXISTS quizzes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            data TEXT NOT NULL
    )
    """)
    DBcommunications.commit()
    DBcommunications.close()

def save_to_database(quiz_name,quiz_data):
    DBcommunications = get_database()
    DBcommunications.execute(
        "INSERT INTO quizzes (name, data) VALUES (?, ?)",
        (
            quiz_name,
            json.dumps(quiz_data)
        )
    )
    DBcommunications.commit()
    DBcommunications.close()

    rows = get_database().execute("SELECT * FROM quizzes").fetchall()
    print(rows)

@app.route("/getQuizData")
def get_all_quizzes():
    DBcommunications = get_database()
    rows = DBcommunications.execute(
        "SELECT id, name FROM quizzes"
        ).fetchall()

    DBcommunications.close()
    return jsonify([dict(row) for row in rows])

@app.route("/getQuiz/<int:quiz_id>")
def get_quiz(quiz_id):
    DBcommunications = get_database()

    row = DBcommunications.execute(
        "SELECT data FROM quizzes WHERE id = ?",
        (quiz_id,)
    ).fetchone()

    DBcommunications.close()
    return jsonify(json.loads(row["data"]))

if __name__ == "__main__":
    init_database()
    app.run(debug=True)