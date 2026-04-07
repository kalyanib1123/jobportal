from flask import Flask, render_template, request, jsonify
import sqlite3
from flask_jwt_extended import JWTManager, create_access_token, jwt_required

app = Flask(__name__)

# 🔐 JWT CONFIG
app.config["JWT_SECRET_KEY"] = "secret123"
jwt = JWTManager(app)

# 🗄️ DATABASE CONNECTION
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


# ================= FRONTEND ROUTES =================

@app.route('/')
def home():
    return render_template("index.html")

@app.route('/login')
def login_page():
    return render_template("login.html")

@app.route('/register')
def register_page():
    return render_template("register.html")

@app.route('/dashboard')
def dashboard_page():
    return render_template("dashboard.html")


# ================= API ROUTES =================

# 🔹 REGISTER
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"message": "All fields required"}), 400

    try:
        conn = get_db()
        conn.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                     (username, password))
        conn.commit()
        conn.close()

        return jsonify({"message": "User registered successfully"})
    except:
        return jsonify({"message": "User already exists"}), 400


# 🔹 LOGIN (JWT TOKEN)
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json

    username = data.get("username")
    password = data.get("password")

    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    ).fetchone()
    conn.close()

    if user:
        token = create_access_token(identity=username)
        return jsonify({"token": token})
    else:
        return jsonify({"message": "Invalid credentials"}), 401


# 🔹 GET JOBS (PROTECTED)
@app.route('/api/jobs', methods=['GET'])
@jwt_required()
def get_jobs():
    conn = get_db()
    jobs = conn.execute("SELECT * FROM jobs").fetchall()
    conn.close()

    return jsonify([dict(job) for job in jobs])


# 🔹 POST JOB (PROTECTED)
@app.route('/api/post-job', methods=['POST'])
@jwt_required()
def post_job():
    data = request.json

    title = data.get("title")
    company = data.get("company")
    location = data.get("location")

    if not title or not company or not location:
        return jsonify({"message": "All fields required"}), 400

    conn = get_db()
    conn.execute(
        "INSERT INTO jobs (title, company, location) VALUES (?, ?, ?)",
        (title, company, location)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Job posted successfully"})


# ================= RUN =================

if __name__ == '__main__':
    app.run(debug=True)