
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

import sqlite3

app = Flask(__name__)

app.config["SECRET_KEY"] = "change-this-to-a-random-secret"


# DATABASE CONNECTION
def get_db_connection():

    con = sqlite3.connect("students.db")

    con.row_factory = sqlite3.Row

    return con


# CREATE TABLE
def create_table():

    con = get_db_connection()

    con.execute("""
        CREATE TABLE IF NOT EXISTS students (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            email TEXT NOT NULL,

            course TEXT NOT NULL
        )
    """)

    con.commit()

    con.close()


# HOME PAGE - VIEW STUDENTS
@app.route("/")
def home():

    con = get_db_connection()

    students = con.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    con.close()

    return render_template(
        "index.html",
        students=students
    )


# ADD STUDENT
@app.route("/add", methods=["GET", "POST"])
def add_student():

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        email = request.form.get("email", "").strip()

        course = request.form.get("course", "").strip()

        if not name or not email or not course:

            flash("Please fill all the fields.")

            return redirect(url_for("add_student"))

        con = get_db_connection()

        con.execute(
            """
            INSERT INTO students (name, email, course)
            VALUES (?, ?, ?)
            """,
            (name, email, course)
        )

        con.commit()

        con.close()

        flash("Student added successfully!")

        return redirect(url_for("home"))

    return render_template("add_student.html")


# EDIT STUDENT
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    con = get_db_connection()

    student = con.execute(
        "SELECT * FROM students WHERE id = ?",
        (id,)
    ).fetchone()

    if student is None:

        con.close()

        return "Student not found", 404

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        email = request.form.get("email", "").strip()

        course = request.form.get("course", "").strip()

        if not name or not email or not course:

            con.close()

            flash("Please fill all the fields.")

            return redirect(url_for("edit_student", id=id))

        con.execute("""
            UPDATE students
            SET name = ?, email = ?, course = ?
            WHERE id = ?
            """, 
            (name, email, course, id)
            )

        con.commit()

        con.close()

        flash("Student updated successfully!")

        return redirect(url_for("home"))

    con.close()

    return render_template(
        "edit_student.html",
        student=student
    )


# DELETE STUDENT
@app.route("/delete/<int:id>", methods=["POST"])
def delete_student(id):

    con = get_db_connection()

    con.execute(
        "DELETE FROM students WHERE id = ?",
        (id,)
    )

    con.commit()

    con.close()

    flash("Student deleted successfully!")

    return redirect(url_for("home"))


# RUN APPLICATION
if __name__ == "__main__":

    create_table()

    app.run(debug=True)
