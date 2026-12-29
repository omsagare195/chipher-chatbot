from flask import Flask, render_template, request, redirect

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    
    if username == "om" and password == "cipher2026":
        return redirect("http://localhost:3000")
    
    return render_template(
        "login.html",
        error="ACCESS DENIED. Invalid credentials."
    )


if __name__ == "__main__":
    app.run(port=5000, debug=True)
