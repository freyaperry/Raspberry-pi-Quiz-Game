from flask import Flask
from flask import jsonify
from flask import render_template as render
from flask import request
import os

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

@app.route("/geminiApi")
def generateQuiz():

    prompt = """ Extract 5 Quiz Questions from the following text alongside one correct corresponding Quiz answer and 3 incorrect Quiz answers. Provide an explanation of the correct answer. Do not use phrases such as "The text states that". 

Python is a high-level, interpreted programming language created by Guido van Rossum and first released in 1991.
It is widely used for web development, data analysis, machine learning, automation, scientific computing, and
system scripting. Python emphasizes readability, using indentation instead of braces, and has a syntax similar to
English, making it beginner-friendly yet powerful for professionals.

Key Features
- Cross-platform: Runs on Windows, macOS, Linux, and more.
- Multi-paradigm: Supports procedural, object-oriented, and functional programming.
- Rich Standard Library: Comes with modules for file I/O, networking, math, and more.
- Extensive Ecosystem: Thousands of third-party packages via PyPI for domains like AI, web, and data science.
- Interpreted & Interactive: Code executes immediately, enabling rapid prototyping.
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
        return data
    # BYPASS END ===========================================================
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        #model="gemini-2.5-flash", #backup model 1
        contents=prompt,
        config = {
            "response_mime_type": "application/json",
            "response_json_schema": Quiz.model_json_schema(),
        },
    )

    quiz = Quiz.model_validate_json(response.text)
    print(quiz)

    return jsonify(quiz.model_dump())


from elevenlabs import ElevenLabs, stream
ELclient = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
@app.route("/elevenlabsApi")
def generateTTS():
    script = request.args.get("script")
    audio = ELclient.text_to_speech.stream(text = script, voice_id="JBFqnCBsd6RMkjVDRZzb")
    stream(audio)

if __name__ == "__main__":
    app.run(debug=True)