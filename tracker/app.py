from reportlab.pdfgen import canvas
from flask import send_file
import sqlite3
import os
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, session, redirect,send_file,url_for

app = Flask(__name__)
app.secret_key = "fitnesstracker123"
UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ---------------- SPLASH ----------------

@app.route("/splash")
def splash():
    return render_template("splash.html")


# ---------------- HOME ----------------

@app.route("/")
def home():
    return redirect("/splash")


# ---------------- LOGIN PAGE ----------------

@app.route("/login-page")
def login_page():
    return render_template("login.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():

    username = request.form["username"]
    password = request.form["password"]

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )

    user = cursor.fetchone()
    conn.close()

    if user:
        session["username"] = username
        return redirect("/dashboard")
    return "Invalid Username or Password"


# ---------------- REGISTER PAGE ----------------
@app.route("/register")
def register_page():
    return render_template("register.html")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["POST"])
def register():

    username = request.form["username"]
    email = request.form["email"]
    password = request.form["password"]

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO users(username,email,password) VALUES(?,?,?)",
        (username, email, password)
    )

    conn.commit()
    conn.close()
    return redirect("/login-page")


# ---------------- SAVE FITNESS DATA ----------------
@app.route("/save", methods=["POST"])
def save():

    username = session["username"]

    height = float(request.form["height"])
    weight = float(request.form["weight"])
    activity = request.form["activity"]

    h = height / 100
    bmi = weight / (h * h)

    if bmi < 18.5:
        status = "Underweight"
    elif bmi < 25:
        status = "Normal"
    elif bmi < 30:
        status = "Overweight"
    else:
        status = "Obese"

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO fitness(username,height,weight,activity,bmi,status)
    VALUES(?,?,?,?,?,?)
    """, (username, height, weight, activity, bmi, status))

    conn.commit()
    conn.close()

    return redirect("/dashboard?success=1")
    
# ---------------- HISTORY ----------------
@app.route("/history")
def history():

    username = session.get("username")

    if not username:
        return redirect("/login-page")

    search = request.args.get("search", "")

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    if search:

        cursor.execute("""
            SELECT *
            FROM fitness
            WHERE username=?
            AND activity LIKE ?
            ORDER BY id DESC
        """, (username, "%" + search + "%"))

    else:

        cursor.execute("""
            SELECT *
            FROM fitness
            WHERE username=?
            ORDER BY id DESC
        """, (username,))

    records = cursor.fetchall()

    conn.close()

    return render_template(
        "history.html",
        records=records,
        search=search
    )

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():

    session.clear()

    return render_template("login.html")
from datetime import datetime

@app.route("/dashboard")
def dashboard():

    username = session.get("username")
    success = request.args.get("success")

    if not username:
        return redirect("/login-page")

    # Greeting
    hour = datetime.now().hour

    if hour < 12:
        greeting = "Good Morning ☀️"
    elif hour < 17:
        greeting = "Good Afternoon 🌤️"
    else:
        greeting = "Good Evening 🌙"

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    # Total Records
    # Get photo
    cursor.execute(
    "SELECT photo FROM users WHERE username=?",
    (username,)
)

    row = cursor.fetchone()

    photo = row[0] if row else None

# Total records
    cursor.execute(
    "SELECT COUNT(*) FROM fitness WHERE username=?",
    (username,)
)

    total_records =cursor.fetchone()[0]
    # Latest BMI, Activity and Weight
    cursor.execute("""
        SELECT bmi, activity, weight
        FROM fitness
        WHERE username=?
        ORDER BY id DESC
        LIMIT 1
    """, (username,))

    data = cursor.fetchone()

    if data:
        latest_bmi = round(data[0], 2)
        latest_activity = data[1]
        latest_weight = data[2]
    else:
        latest_bmi = 0
        latest_activity = "No Activity"
        latest_weight = 0

    conn.close()

    return render_template(
    "dashboard.html",
    username=username,
    greeting=greeting,
    total_records=total_records,
    latest_bmi=latest_bmi,
    latest_activity=latest_activity,
    latest_weight=latest_weight,
    success=success,
    photo=photo
)
@app.route("/delete/<int:id>")
def delete(id):

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM fitness WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/history")
@app.route("/edit/<int:id>")
def edit(id):

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM fitness WHERE id=?", (id,))
    record = cursor.fetchone()

    conn.close()

    return render_template("edit.html", record=record)
@app.route("/update/<int:id>", methods=["POST"])
def update(id):

    height = float(request.form["height"])
    weight = float(request.form["weight"])
    activity = request.form["activity"]

    h = height / 100
    bmi = weight / (h * h)

    if bmi < 18.5:
        status = "Underweight"
    elif bmi < 25:
        status = "Normal"
    elif bmi < 30:
        status = "Overweight"
    else:
        status = "Obese"

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE fitness
    SET height=?, weight=?, activity=?, bmi=?, status=?
    WHERE id=?
    """, (height, weight, activity, bmi, status, id))

    conn.commit()
    conn.close()

    return redirect("/history")
@app.route("/charts")
def charts():

    username = session["username"]

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT date, bmi
        FROM fitness
        WHERE username=?
        ORDER BY id
    """, (username,))

    rows = cursor.fetchall()
    conn.close()

    labels = []
    bmi = []

    for row in rows:
        labels.append(row[0][:10])
        bmi.append(round(row[1], 2))

    return render_template(
        "charts.html",
        labels=labels,
        bmi=bmi
    )
@app.route("/profile")
def profile():

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    username = session["username"]

    cursor.execute(
        "SELECT email, photo FROM users WHERE username=?",
        (username,)
    )
    user = cursor.fetchone()

    cursor.execute("""
        SELECT height, weight, bmi, activity
        FROM fitness
        WHERE username=?
        ORDER BY id DESC
        LIMIT 1
    """, (username,))

    fitness = cursor.fetchone()

    conn.close()

    email = user[0]
    if user and user[1]:
      photo = url_for('static', filename='uploads/' + user[1])
    else:
      photo = url_for('static',filename='default.png')
    if fitness:
        height, weight, bmi, activity = fitness
    else:
        height = weight = bmi = activity = "Not Available"

    return render_template(
        "profile.html",
        username=username,
        email=email,
        photo=photo,
        height=height,
        weight=weight,
        bmi=bmi,
        activity=activity
    )
@app.route("/calories", methods=["GET", "POST"])
def calories():

    if request.method == "POST":

        weight = float(request.form["weight"])
        activity = request.form["activity"]
        minutes = float(request.form["minutes"])

        # MET values
        met = {
            "Walking": 3.5,
            "Running": 9.8,
            "Cycling": 7.5,
            "Gym Workout": 6.0
        }

        calories = (met[activity] * weight * 3.5 / 200) * minutes
        calories = round(calories, 2)

        return render_template(
            "calories.html",
            calories=calories
        )

    return render_template("calories.html")
@app.route("/water", methods=["GET", "POST"])
def water():

    if request.method == "POST":

        glasses = int(request.form["glasses"])

        return render_template(
            "water.html",
            glasses=glasses
        )

    return render_template("water.html")
@app.route("/goals", methods=["GET", "POST"])
def goals():

    if request.method == "POST":

        goal = int(request.form["goal"])
        completed = int(request.form["completed"])

        percentage = int((completed / goal) * 100)

        if percentage > 100:
            percentage = 100

        return render_template(
            "goals.html",
            percentage=percentage
        )

    return render_template("goals.html")
@app.route("/download")
def download():

    username = session["username"]

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT height, weight, activity, bmi, status, date
        FROM fitness
        WHERE username=?
        ORDER BY id DESC
    """, (username,))

    records = cursor.fetchall()
    conn.close()

    filename = "fitness_report.pdf"
    pdf = canvas.Canvas(filename)

    pdf.setTitle("Fitness Report")

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(180, 800, "Fitness Tracker Report")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 770, f"Username: {username}")

    y = 740

    for row in records:

        pdf.drawString(
            50,
            y,
            f"Height: {row[0]} cm   Weight: {row[1]} kg   Activity: {row[2]}"
        )

        y -= 20

        pdf.drawString(
            50,
            y,
            f"BMI: {row[3]:.2f}   Status: {row[4]}   Date: {row[5]}"
        )

        y -= 30

        if y < 60:
            pdf.showPage()
            y = 800

    pdf.save()

    return send_file(filename, as_attachment=True)
# ---------------- RUN APP ----------------
@app.route("/upload-photo", methods=["GET", "POST"])
def upload_photo():

    if "username" not in session:
        return redirect("/login-page")

    if request.method == "POST":

        file = request.files["photo"]

        if file.filename != "":

            filename = secure_filename(file.filename)

            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

            # Save filename in database
            conn = sqlite3.connect("fitness.db")
            cursor = conn.cursor()

            cursor.execute(
                "UPDATE users SET photo=? WHERE username=?",
                (filename, session["username"])
            )

            conn.commit()
            conn.close()

            return redirect("/dashboard")

    return render_template("upload_photo.html")

    return render_template("upload_photo.html")
@app.route("/diet", methods=["GET", "POST"])
def diet():

    username = session["username"]

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    if request.method == "POST":

        meal = request.form["meal"]
        food = request.form["food"]
        calories = int(request.form["calories"])
        protein = float(request.form["protein"])
        carbs = float(request.form["carbs"])
        fats = float(request.form["fats"])

        cursor.execute("""
        INSERT INTO diet
        (username,meal,food,calories,protein,carbs,fats)
        VALUES(?,?,?,?,?,?,?)
        """,(username,meal,food,calories,protein,carbs,fats))

        conn.commit()

    cursor.execute("""
    SELECT *
    FROM diet
    WHERE username=?
    ORDER BY id DESC
    """,(username,))

    meals = cursor.fetchall()

    cursor.execute("""
    SELECT
    SUM(calories),
    SUM(protein),
    SUM(carbs),
    SUM(fats)
    FROM diet
    WHERE username=?
    """,(username,))

    totals = cursor.fetchone()

    conn.close()

    return render_template(
        "diet.html",
        meals=meals,
        total_calories=totals[0] or 0,
        total_protein=totals[1] or 0,
        total_carbs=totals[2] or 0,
        total_fats=totals[3] or 0
    )
@app.route("/workout", methods=["GET", "POST"])
def workout():

    if "username" not in session:
        return redirect("/login-page")

    username = session["username"]

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    if request.method == "POST":

        day = request.form["day"]
        exercise = request.form["exercise"]
        sets = request.form["sets"]
        reps = request.form["reps"]
        duration = request.form["duration"]

        cursor.execute("""
        INSERT INTO workout(username,day,exercise,sets,reps,duration)
        VALUES(?,?,?,?,?,?)
        """, (username, day, exercise, sets, reps, duration))

        conn.commit()

    cursor.execute("""
    SELECT * FROM workout
    WHERE username=?
    ORDER BY id DESC
    """, (username,))

    workouts = cursor.fetchall()

    conn.close()

    return render_template("workout.html", workouts=workouts)
@app.route("/settings")
def settings():

    if "username" not in session:
        return redirect("/login-page")

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT username,email,photo FROM users WHERE username=?",
        (session["username"],)
    )

    user = cursor.fetchone()

    conn.close()

    return render_template("settings.html", user=user)
if __name__ == "__main__":
    app.run(debug=True)