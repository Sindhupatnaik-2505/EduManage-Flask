from flask import Flask, render_template, request, redirect, Response, flash, session
import csv
import sqlite3
from io import StringIO

app = Flask(__name__)
app.secret_key = "edumanage123"

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "chinnu" and password == "chinnu123":

            session["user"] = username
            return redirect("/")

        else:
            return render_template(
                "login.html",
                error="❌ Invalid Username or Password"
            )

    return render_template("login.html")
@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/login")
@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    # Total Students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Total Branches
    cursor.execute("SELECT COUNT(DISTINCT branch) FROM students")
    total_branches = cursor.fetchone()[0]

    # Year-wise count
    cursor.execute("""
        SELECT year, COUNT(*)
        FROM students
        GROUP BY year
        ORDER BY year
    """)

    year_stats = cursor.fetchall()

    # Initialize counts
    year1 = 0
    year2 = 0
    year3 = 0
    year4 = 0

    # Assign counts
    for year, count in year_stats:
        if int(year) == 1:
            year1 = count
        elif int(year) == 2:
            year2 = count
        elif int(year) == 3:
            year3 = count
        elif int(year) == 4:
            year4 = count

    # Branch-wise count
    cursor.execute("""
        SELECT branch, COUNT(*)
        FROM students
        GROUP BY branch
    """)

    branch_stats = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        total_students=total_students,
        total_branches=total_branches,
        branch_stats=branch_stats,
        year1=year1,
        year2=year2,
        year3=year3,
        year4=year4
    )

@app.route("/add", methods=["GET", "POST"])
def add_student():
    if "user" not in session:
        return redirect("/login")
    if request.method == "POST":

        name = request.form["name"]
        roll = request.form["roll"]
        branch = request.form["branch"]
        year = request.form["year"]

        conn = sqlite3.connect("students.db")
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO students(name, roll, branch, year) VALUES(?,?,?,?)",
                (name, roll, branch, year)
            )

            conn.commit()

            flash("✅ Student added successfully!", "success")
            return redirect("/students")

        except sqlite3.IntegrityError:

            flash("❌ Roll Number already exists!", "error")

            return redirect("/add")

        finally:
            conn.close()

    return render_template("add_student.html")
@app.route("/students")
def students():
    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students ORDER BY roll ASC")
    students = cursor.fetchall()

    conn.close()

    return render_template("students.html", students=students)
@app.route("/view/<int:id>")
def view_student(id):

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    )

    student = cursor.fetchone()

    conn.close()

    return render_template(
        "view_student.html",
        student=student
    )
@app.route("/search", methods=["GET", "POST"])
def search_student():
    if "user" not in session:
        return redirect("/login")

    students = []
    message = ""

    if request.method == "POST":

        keyword = request.form["keyword"]

        conn = sqlite3.connect("students.db")
        cursor = conn.cursor()

        cursor.execute("""
    SELECT * FROM students
    WHERE roll LIKE ?
       OR name LIKE ?
       OR branch LIKE ?
       OR year LIKE ?
    ORDER BY roll ASC
    """, (
    '%' + keyword + '%',
    '%' + keyword + '%',
    '%' + keyword + '%',
    '%' + keyword + '%'
    ))

        students = cursor.fetchall()

        conn.close()

        if not students:
            message = "❌ No student found."

    return render_template(
        "search.html",
        students=students,
        message=message
    )
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):
    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        roll = request.form["roll"]
        branch = request.form["branch"]
        year = request.form["year"]

        cursor.execute("""
            UPDATE students
            SET name=?, roll=?, branch=?, year=?
            WHERE id=?
        """, (name, roll, branch, year, id))

        conn.commit()
        conn.close()
        flash("✅ Student updated successfully!", "success")
        return redirect("/students")

    cursor.execute("SELECT * FROM students WHERE id=?", (id,))
    student = cursor.fetchone()

    conn.close()

    return render_template("edit.html", student=student)
@app.route("/delete/<int:id>")
def delete_student(id):
    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()
    flash("🗑️ Student deleted successfully!", "success")
    return redirect("/students")

@app.route("/export")
def export_csv():
    if "user" not in session:
        return redirect("/login")
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, roll, branch, year
        FROM students
        ORDER BY roll ASC
    """)

    students = cursor.fetchall()
    conn.close()

    output = StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow(["Name", "Roll", "Branch", "Year"])

    # Data
    writer.writerows(students)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=students.csv"
        }
    )
if __name__ == "__main__":
    app.run(debug=True)