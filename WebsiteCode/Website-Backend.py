# Flask Imports
from flask import Flask
from flask import jsonify
from flask import request
from flask import render_template as render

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

# Gemini API
from google import genai as geminiAI
from pydantic import BaseModel, Field
from typing import List

client = geminiAI.Client(api_key=os.getenv("GEMINI_API_KEY"))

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
# BYPASS START ===========================================================
    bypass = input("Type 'y' to bypass GENAI, anything else to ignore: ")
    if bypass.lower() == 'y':
        data = {
  "questions": [
    {
      "answers": [
        "James Gosling in 1995",
        "Guido van Rossum in 1991",
        "Bjarne Stroustrup in 1985",
        "Dennis Ritchie in 1972"
      ],
      "correct": 1,
      "explanation": "The text states that Python was created by Guido van Rossum and first released in 1991.",
      "question": "Who is the creator of Python and when was it first released?"
    },
    {
      "answers": [
        "Using curly braces",
        "Using semicolons",
        "Using indentation",
        "Using parentheses"
      ],
      "correct": 2,
      "explanation": "Python emphasizes readability by using indentation instead of braces to define code blocks.",
      "question": "How does Python primarily distinguish code blocks to ensure readability?"
    },
    {
      "answers": [
        "Only procedural programming",
        "Strictly object-oriented programming",
        "Procedural, object-oriented, and functional programming",
        "Only functional programming"
      ],
      "correct": 2,
      "explanation": "The text describes Python as multi-paradigm, supporting procedural, object-oriented, and functional programming.",
      "question": "According to the text, which programming paradigms does Python support?"
    }
  ]
}
        save_to_database(data)
        return data
    # BYPASS END ===========================================================
    response = client.models.generate_content(
        #model="gemini-3-flash-preview",
        #model="gemini-2.5-flash", #backup model 1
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
    save_to_database(quiz.model_dump())

    return jsonify(quiz.model_dump())

from elevenlabs import ElevenLabs, stream
ELclient = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
@app.route("/elevenlabsApi")
def generateTTS():
    script = request.args.get("script")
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

def save_to_database(quiz_data):
    DBcommunications = get_database()
    DBcommunications.execute(
        "INSERT INTO quizzes (name, data) VALUES (?, ?)",
        (
            "Generated Quiz",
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