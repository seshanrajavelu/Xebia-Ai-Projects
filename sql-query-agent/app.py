from flask import Flask, render_template, request
from agent import run_agent

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    question = ""
    if request.method == "POST":
        question = request.form.get("question", "").strip()
        if question:
            result = run_agent(question)
    return render_template("index.html", result=result, question=question)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
