from flask import Flask, render_template, request,flash
import sqlite3
from werkzeug.security import check_password_hash, generate_password_hash
from flask import request, session, redirect, url_for

from database import create_tables
app = Flask(__name__)
app.secret_key = "knowing the death time"
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()

            cursor.execute(
                "SELECT * FROM users WHERE email=?",
                (email,)
            )

            existing_user = cursor.fetchone()

            if existing_user:
                flash("Email already registered", "error")
                return redirect("/login")

            hashed_password = generate_password_hash(password)

            cursor.execute(
                "INSERT INTO users(username,email,password) VALUES(?,?,?)",
                (username, email, hashed_password)
            )

            conn.commit()

            return redirect("/login")

    # GET
    return render_template("register.html")

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        username=session["username"]
    )
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM users WHERE email=?",
                (email,)
            )
            user = cursor.fetchone()

        if user and check_password_hash(user[3], password):
            session["user_id"] = user[0]
            session["username"] = user[1]

            flash("Login successful", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password", "error")
        return redirect(url_for("login"))

    return render_template("login.html")

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))

@app.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT username, bio FROM users WHERE id=?",
        (session["user_id"],)
    )

    user = cursor.fetchone()

    conn.close()

    return render_template(
        "profile.html",
        username=user[0],
        bio=user[1]
    )
@app.route("/edit-profile", methods=["GET", "POST"])
def edit_profile():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == "POST":

        username = request.form["username"]
        bio = request.form["bio"]

        cursor.execute(
            """
            UPDATE users
            SET username=?, bio=?
            WHERE id=?
            """,
            (username, bio, session["user_id"])
        )

        conn.commit()

        session["username"] = username

        flash("Profile updated successfully", "success")

        conn.close()

        return redirect(url_for("profile"))

    cursor.execute(
        """
        SELECT username, bio
        FROM users
        WHERE id=?
        """,
        (session["user_id"],)
    )

    user = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_profile.html",
        user=user
    )
@app.route("/forgot-password")
def forgot_password():

    return render_template("forgot_password.html")
@app.route("/change-password", methods=["GET", "POST"])
def change_password():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        current_password = request.form["current_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        if new_password != confirm_password:
            flash("Passwords do not match", "error")
            return redirect(url_for("change_password"))

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT password FROM users WHERE id=?",
            (session["user_id"],)
        )

        user = cursor.fetchone()

        if not check_password_hash(user[0], current_password):
            flash("Current password is incorrect", "error")
            conn.close()
            return redirect(url_for("change_password"))

        hashed_password = generate_password_hash(new_password)

        cursor.execute(
            "UPDATE users SET password=? WHERE id=?",
            (hashed_password, session["user_id"])
        )

        conn.commit()
        conn.close()

        flash("Password changed successfully", "success")
        return redirect(url_for("profile"))

    return render_template("change_password.html")
if __name__ == "__main__":

    create_tables()

    app.run(debug=True)