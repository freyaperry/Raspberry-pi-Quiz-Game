from flask import Flask
from flask import render_template as render

app = Flask(__name__)

@app.route("/")
def homePage():
    return render("Website-Homepage.html")

@app.route("/quizPage")
def quizPage():
    return render("Website-Quiz.html")

if __name__ == "__main__":
    app.run(debug=True)