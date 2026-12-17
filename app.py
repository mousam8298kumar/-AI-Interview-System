import os
import re
import secrets
import random
import sqlite3
import webbrowser

from threading import Timer

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from flask_session import Session


# =====================================================
# 1. FLASK CONFIGURATION
# =====================================================

app = Flask(__name__)

os.makedirs(app.instance_path, exist_ok=True)

# Persistent secret key
SECRET_FILE = os.path.join(app.instance_path, "secret_key.txt")

app.secret_key = os.environ.get("FLASK_SECRET_KEY")

if not app.secret_key:

    if os.path.exists(SECRET_FILE):

        with open(SECRET_FILE, "r") as file:
            app.secret_key = file.read().strip()

    else:

        app.secret_key = secrets.token_hex(32)

        with open(SECRET_FILE, "w") as file:
            file.write(app.secret_key)


# =====================================================
# 2. SERVER-SIDE SESSION CONFIGURATION
# =====================================================

app.config["SESSION_TYPE"] = "filesystem"

app.config["SESSION_FILE_DIR"] = os.path.join(
    app.instance_path,
    "flask_session"
)

app.config["SESSION_PERMANENT"] = False
app.config["SESSION_USE_SIGNER"] = True

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.config["SESSION_COOKIE_SECURE"] = (
    os.environ.get("FLASK_HTTPS", "false").lower() == "true"
)

os.makedirs(app.config["SESSION_FILE_DIR"], exist_ok=True)

Session(app)


# =====================================================
# 3. DATABASE CONFIGURATION
# =====================================================

DATABASE = os.path.join(
    app.instance_path,
    "interview.db"
)


def get_db_connection():

    conn = sqlite3.connect(
        DATABASE,
        timeout=10
    )

    conn.row_factory = sqlite3.Row

    return conn


# =====================================================
# 4. CREATE DATABASE TABLE
# =====================================================

def create_table():

    conn = get_db_connection()

    try:

        cursor = conn.cursor()

        cursor.execute("""

            CREATE TABLE IF NOT EXISTS candidates (

                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age TEXT NOT NULL,
                mobile TEXT NOT NULL,
                role TEXT NOT NULL,
                feedback TEXT NOT NULL

            )

        """)

        conn.commit()

    finally:

        conn.close()


# =====================================================
# 5. INTERVIEW QUESTIONS
# =====================================================

QUESTIONS = {

    "Software Engineer": [

        "What is the difference between a list and a tuple in Python?",

        "How do you handle errors in a program?",

        "Explain what a REST API is."

    ],

    "Data Analyst": [

        "What's the difference between mean and median?",

        "How do you handle missing data?",

        "What is a p-value in statistics?"

    ],

    "Full Stack Developer": [

        "Tell me about the end-to-end tech stack used in your application?",

        "What's the role of middleware in Express?",

        "How do you optimize database queries in a full stack app?"

    ],

    "Frontend Developer": [

        "What are the benefits of using CSS Flexbox?",

        "How do you handle browser compatibility issues?",

        "Explain the Virtual DOM in React."

    ],

    "AI Engineer": [

        "What's the difference between supervised and unsupervised learning?",

        "How do you prevent overfitting in a neural network?",

        "Explain what a transformer model is."

    ],

    "DevOps Engineer": [

        "What is the purpose of Docker containers?",

        "How does CI/CD improve software delivery?",

        "Explain Infrastructure as Code."

    ],

    "Cybersecurity Analyst": [

        "What is a zero-day vulnerability?",

        "How do you mitigate a DDoS attack?",

        "Explain the principle of least privilege."

    ]

}


# =====================================================
# 6. QUESTION-BASED EVALUATION KEYWORDS
# =====================================================

# Each inner list represents one concept.
# Alternative words can also receive credit.

EVALUATION_KEYWORDS = {

    "Software Engineer": [

        [
            ["list"],
            ["tuple"],
            ["mutable", "can be changed"],
            ["immutable", "cannot be changed"]
        ],

        [
            ["exception"],
            ["try"],
            ["except"],
            ["error handling", "error"]
        ],

        [
            ["rest"],
            ["api", "application programming interface"],
            ["http"],
            ["request", "response"]
        ]

    ],

    "Data Analyst": [

        [
            ["mean", "average"],
            ["median", "middle value"],
            ["outlier"],
            ["sorted", "ascending order"]
        ],

        [
            ["missing data"],
            ["null", "nan", "none"],
            ["imputation", "fill missing"],
            ["deletion", "remove missing"]
        ],

        [
            ["p-value"],
            ["hypothesis"],
            ["significance"],
            ["probability"]
        ]

    ],

    "Full Stack Developer": [

        [
            ["frontend"],
            ["backend"],
            ["database"],
            ["api"]
        ],

        [
            ["middleware"],
            ["request"],
            ["response"],
            ["next function", "next"]
        ],

        [
            ["index", "indexing"],
            ["query optimization", "optimize query"],
            ["database"],
            ["execution time", "performance"]
        ]

    ],

    "Frontend Developer": [

        [
            ["flexbox"],
            ["alignment"],
            ["responsive"],
            ["layout"]
        ],

        [
            ["browser compatibility"],
            ["cross browser"],
            ["testing"],
            ["css prefix", "vendor prefix"]
        ],

        [
            ["virtual dom"],
            ["react"],
            ["rendering"],
            ["component"]
        ]

    ],

    "AI Engineer": [

        [
            ["supervised learning"],
            ["unsupervised learning"],
            ["labelled data", "labeled data"],
            ["unlabelled data", "unlabeled data"]
        ],

        [
            ["overfitting"],
            ["regularization"],
            ["dropout"],
            ["validation data"]
        ],

        [
            ["transformer"],
            ["attention mechanism", "self attention"],
            ["encoder"],
            ["decoder"]
        ]

    ],

    "DevOps Engineer": [

        [
            ["docker"],
            ["container"],
            ["image"],
            ["isolation"]
        ],

        [
            ["continuous integration", "ci"],
            ["continuous delivery", "continuous deployment", "cd"],
            ["automation"],
            ["pipeline"]
        ],

        [
            ["infrastructure as code"],
            ["automation"],
            ["configuration"],
            ["version control"]
        ]

    ],

    "Cybersecurity Analyst": [

        [
            ["zero day", "zero-day"],
            ["vulnerability"],
            ["exploit"],
            ["patch"]
        ],

        [
            ["ddos"],
            ["traffic"],
            ["firewall"],
            ["mitigation", "rate limiting"]
        ],

        [
            ["least privilege"],
            ["access control"],
            ["permission"],
            ["minimum access"]
        ]

    ]

}


# =====================================================
# 7. FEEDBACK CRITERIA
# =====================================================

FEEDBACK_CRITERIA = [

    "Clarity of communication",
    "Technical depth",
    "Confidence",
    "Engagement",
    "Role-specific knowledge"

]


# =====================================================
# 8. HELPER FUNCTION FOR KEYWORD MATCHING
# =====================================================

def normalize_text(text):

    text = text.lower()

    text = re.sub(r"[^a-z0-9\s]", " ", text)

    text = re.sub(r"\s+", " ", text).strip()

    return text


def evaluate_answer(answer, expected_groups):

    normalized_answer = normalize_text(answer)

    matched_concepts = []
    missed_concepts = []

    for group in expected_groups:

        found = False

        for keyword in group:

            normalized_keyword = normalize_text(keyword)

            pattern = r"\b" + re.escape(normalized_keyword) + r"\b"

            if re.search(pattern, normalized_answer):

                found = True
                matched_concepts.append(keyword)

                break

        if not found:

            missed_concepts.append(group[0])

    total_concepts = len(expected_groups)

    if total_concepts == 0:

        return 0, matched_concepts, missed_concepts

    keyword_score = (
        len(matched_concepts) / total_concepts
    ) * 100

    return (
        keyword_score,
        matched_concepts,
        missed_concepts
    )


# =====================================================
# 9. HOME PAGE
# =====================================================

@app.route("/")

def index():

    return render_template("index.html")


# =====================================================
# 10. START INTERVIEW
# =====================================================

@app.route("/start_interview", methods=["POST"])

def start_interview():

    name = request.form.get("name", "").strip()

    age = request.form.get("age", "").strip()

    mobile = request.form.get("mobile", "").strip()

    role = request.form.get("role", "").strip()


    # Validate candidate information

    if not all([name, age, mobile, role]):

        flash("Please fill in all required fields.")

        return redirect(url_for("index"))


    if len(name) > 100 or len(age) > 3 or len(mobile) > 20:

        flash("Please enter valid candidate information.")

        return redirect(url_for("index"))


    # Validate role

    if role not in QUESTIONS:

        flash("Please select a valid interview role.")

        return redirect(url_for("index"))


    # Clear previous session

    session.clear()


    # Store candidate information

    session["name"] = name
    session["age"] = age
    session["mobile"] = mobile
    session["role"] = role


    # Initialize interview data

    session["answers"] = []
    session["engagement_scores"] = []
    session["questions_asked"] = []

    session["question_index"] = -1
    session["interview_active"] = True


    # Welcome message

    welcome_message = (

        f"Hello {name}! Welcome to your AI interview "

        f"for the role of {role}. "

        "I'm excited to get started. How's your day going?"

    )


    session["current_question"] = welcome_message

    session["questions_asked"].append(welcome_message)


    return render_template(

        "interview.html",

        question=welcome_message,

        role=role,

        name=name

    )


# =====================================================
# 11. SUBMIT ANSWER
# =====================================================

@app.route("/submit_answer", methods=["POST"])

def submit_answer():

    # Check active interview

    if not session.get("interview_active"):

        return redirect(url_for("index"))


    role = session.get("role")


    if role not in QUESTIONS:

        session.clear()

        return redirect(url_for("index"))


    answers = session.get("answers", [])

    engagement_scores = session.get("engagement_scores", [])


    # Four responses are expected:
    # One welcome response and three technical answers.

    if len(answers) >= len(QUESTIONS[role]) + 1:

        return redirect(url_for("index"))


    # Get candidate answer

    answer = request.form.get("answer", "").strip()

    answer = answer[:5000]


    # Get engagement score

    try:

        engagement = float(
            request.form.get("engagement", 0)
        )

    except (ValueError, TypeError):

        engagement = 0


    engagement = max(0.0, min(1.0, engagement))


    # Save answer and engagement

    answers.append(answer)

    engagement_scores.append(engagement)

    session["answers"] = answers

    session["engagement_scores"] = engagement_scores

    session.modified = True


    # Move to next question

    question_index = session.get("question_index", -1)

    question_index += 1

    session["question_index"] = question_index


    # Display next question

    if question_index < len(QUESTIONS[role]):

        next_question = QUESTIONS[role][question_index]

        session["current_question"] = next_question

        questions_asked = session.get("questions_asked", [])

        questions_asked.append(next_question)

        session["questions_asked"] = questions_asked

        session.modified = True


        return render_template(

            "interview.html",

            question=next_question,

            role=role,

            name=session.get("name")

        )


    # =================================================
    # INTERVIEW COMPLETED
    # =================================================

    feedback, areas_to_improve, missed_answers = generate_feedback()


    # =================================================
    # SAVE CANDIDATE INFORMATION
    # =================================================

    conn = get_db_connection()

    try:

        cursor = conn.cursor()

        cursor.execute("""

            INSERT INTO candidates (

                name,
                age,
                mobile,
                role,
                feedback

            )

            VALUES (?, ?, ?, ?, ?)

        """, (

            session.get("name"),
            session.get("age"),
            session.get("mobile"),
            role,
            feedback

        ))

        conn.commit()

    finally:

        conn.close()


    # End interview session

    session.clear()


    return render_template(

        "feedback.html",

        feedback=feedback,

        areas_to_improve=areas_to_improve,

        missed_answers=missed_answers

    )


# =====================================================
# 12. GENERATE INTERVIEW FEEDBACK
# =====================================================

def generate_feedback():

    answers = session.get("answers", [])

    engagement_scores = session.get("engagement_scores", [])

    role = session.get("role")

    questions_asked = session.get("questions_asked", [])


    total_score = 0

    technical_scores = []

    missed_answers = []

    detailed_feedback = []


    expected_questions = QUESTIONS.get(role, [])

    expected_keywords = EVALUATION_KEYWORDS.get(role, [])


    # Exclude the welcome response from technical scoring.

    technical_answers = answers[1:]

    technical_engagement = engagement_scores[1:]


    # Evaluate technical answers

    for i, question in enumerate(expected_questions):

        answer = (
            technical_answers[i]
            if i < len(technical_answers)
            else ""
        )

        engagement = (
            technical_engagement[i]
            if i < len(technical_engagement)
            else 0
        )


        # Check empty answer

        if not answer.strip():

            technical_scores.append(0)

            missed_answers.append({

                "question": question,

                "message": "You did not provide an answer."

            })

            detailed_feedback.append(

                f"For '{question}': No answer was provided."

            )

            continue


        # Evaluate technical concepts

        keyword_score, matched, missed = evaluate_answer(

            answer,

            expected_keywords[i]

        )


        # Engagement contributes 20% of the question score.
        # Technical keyword coverage contributes 80%.

        engagement_score = engagement * 100

        question_score = (

            (keyword_score * 0.80)

            +

            (engagement_score * 0.20)

        )


        question_score = round(question_score)

        technical_scores.append(question_score)


        # Generate question-specific feedback

        if keyword_score >= 75:

            message = "Good technical understanding."

        elif keyword_score >= 50:

            message = "Fair understanding. Improve the missing concepts."

        else:

            message = "More technical knowledge is required."


        detailed_feedback.append(

            f"Question {i + 1}: {message} "

            f"Technical keyword coverage: {round(keyword_score)}%. "

            f"Matched concepts: {', '.join(matched) if matched else 'None'}. "

            f"Concepts to improve: {', '.join(missed) if missed else 'None'}."

        )


    # =================================================
    # CALCULATE FINAL SCORE
    # =================================================

    if technical_scores:

        total_score = round(

            sum(technical_scores) / len(technical_scores)

        )

    else:

        total_score = 0


    total_score = max(0, min(100, total_score))


    # =================================================
    # OVERALL FEEDBACK
    # =================================================

    feedback = (

        f"Your overall interview score is {total_score}%. "

    )


    if total_score >= 80:

        feedback += "Excellent performance! You demonstrated good technical knowledge."

    elif total_score >= 60:

        feedback += "Good effort! Continue improving your technical understanding."

    elif total_score >= 40:

        feedback += "You have a basic understanding, but need more technical practice."

    else:

        feedback += "Keep practising fundamental concepts and improve your technical answers."


    # Add detailed feedback

    if detailed_feedback:

        feedback += " Question-wise feedback: "

        feedback += " ".join(detailed_feedback)


    # =================================================
    # AREAS TO IMPROVE
    # =================================================

    areas_to_improve = random.sample(

        FEEDBACK_CRITERIA,

        random.randint(1, 3)

    )


    if missed_answers:

        areas_to_improve.append("Answering all technical questions")


    # =================================================
    # RETURN RESULTS
    # =================================================

    return (

        feedback,

        areas_to_improve,

        missed_answers

    )


# =====================================================
# 13. RUN APPLICATION
# =====================================================

create_table()


def open_browser():

    webbrowser.open_new("http://127.0.0.1:5000")


if __name__ == "__main__":

    Timer(1, open_browser).start()

    app.run(

        debug=False,

        use_reloader=False,

        host="127.0.0.1",

        port=5000

    )