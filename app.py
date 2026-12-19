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
            ["list", "python list", "square brackets"],
            ["tuple", "python tuple", "parentheses"],
            ["mutable", "modifiable", "can be changed", "elements can change", "items can change"],
            ["immutable", "unchangeable", "cannot be changed", "cannot change", "items cannot change"]
        ],
        [
            ["exception", "exceptions", "exception handling", "runtime error", "runtime errors"],
            ["try", "try block"],
            ["except", "except block", "catch exception", "catch block"],
            ["finally", "finally block", "error handling", "raise exception", "raise an error"]
        ],
        [
            ["rest", "representational state transfer", "restful"],
            ["api", "application programming interface", "web service"],
            ["http", "https", "http methods", "get post put delete"],
            ["request", "response", "client server", "resources", "resource based"]
        ]
    ],
    "Data Analyst": [
        [
            ["mean", "average", "sum divided by count"],
            ["median", "middle value", "middle number"],
            ["outlier", "outliers", "extreme value", "extreme values"],
            ["sorted", "sorting", "after sorting", "ascending order", "ordered data", "arrange the data"]
        ],
        [
            ["missing data", "missing values", "incomplete data"],
            ["null", "nan", "none", "empty value", "blank value"],
            ["imputation", "fill missing", "replace missing", "estimate missing", "mean imputation", "median imputation"],
            ["deletion", "remove missing", "drop missing", "delete rows", "drop rows"]
        ],
        [
            ["p value", "pvalue"],
            ["hypothesis", "null hypothesis", "alternative hypothesis"],
            ["significance", "statistical significance", "significance level", "alpha"],
            ["probability", "evidence against the null", "evidence under the null"]
        ]
    ],
    "Full Stack Developer": [
        [
            ["frontend", "front end", "user interface", "client side"],
            ["backend", "back end", "server side", "server"],
            ["database", "data storage", "db"],
            ["api", "application programming interface", "communication between frontend and backend"]
        ],
        [
            ["middleware", "middleware function"],
            ["request", "incoming request", "http request"],
            ["response", "http response", "send response"],
            ["next function", "next", "pass control", "pass to next middleware"]
        ],
        [
            ["index", "indexing", "database index", "indexes"],
            ["query optimization", "optimize query", "optimized queries", "efficient query"],
            ["database", "db"],
            ["execution time", "performance", "faster query", "reduce query time"]
        ]
    ],
    "Frontend Developer": [
        [
            ["flexbox", "flex box", "display flex"],
            ["alignment", "align items", "justify content", "align elements"],
            ["responsive", "responsive design", "different screen sizes", "screen size"],
            ["layout", "arrange elements", "one dimensional layout", "row and column"]
        ],
        [
            ["browser compatibility", "cross browser", "different browsers"],
            ["testing", "test browsers", "browser testing"],
            ["css prefix", "vendor prefix", "webkit", "moz prefix"],
            ["fallback", "polyfill", "graceful degradation", "feature detection"]
        ],
        [
            ["virtual dom", "virtual document object model"],
            ["react", "reactjs"],
            ["rendering", "re render", "re-render", "update the ui", "updates the interface"],
            ["component", "components", "real dom", "diffing", "reconciliation"]
        ]
    ],
    "AI Engineer": [
        [
            ["supervised learning", "labelled data", "labeled data", "known labels"],
            ["unsupervised learning", "unlabelled data", "unlabeled data", "without labels"],
            ["classification", "regression", "predict labels", "predict outcomes"],
            ["clustering", "find patterns", "group similar data", "discover structure"]
        ],
        [
            ["overfitting", "over fit", "memorize training data"],
            ["regularization", "l1", "l2", "penalty term"],
            ["dropout", "drop out"],
            ["validation data", "validation set", "cross validation", "early stopping"]
        ],
        [
            ["transformer", "transformer architecture"],
            ["attention mechanism", "self attention", "attention"],
            ["encoder", "encoding"],
            ["decoder", "decoding", "positional encoding", "parallel processing"]
        ]
    ],
    "DevOps Engineer": [
        [
            ["docker", "docker engine"],
            ["container", "containers", "lightweight environment"],
            ["image", "docker image", "container image"],
            ["isolation", "isolated", "portability", "consistent environment"]
        ],
        [
            ["continuous integration", "ci", "integrate code", "frequent code integration"],
            ["continuous delivery", "continuous deployment", "cd", "automated release"],
            ["automation", "automated", "automated testing", "automated build"],
            ["pipeline", "build pipeline", "deployment pipeline", "workflow"]
        ],
        [
            ["infrastructure as code", "iac", "define infrastructure as code"],
            ["automation", "automated provisioning", "automatically provision"],
            ["configuration", "configuration files", "desired state"],
            ["version control", "git", "track changes", "reproducible"]
        ]
    ],
    "Cybersecurity Analyst": [
        [
            ["zero day", "zero-day", "unknown vulnerability", "unpatched vulnerability"],
            ["vulnerability", "security flaw", "security weakness"],
            ["exploit", "attacker exploit", "attack code"],
            ["patch", "security update", "mitigation", "workaround"]
        ],
        [
            ["ddos", "distributed denial of service", "denial of service"],
            ["traffic", "malicious traffic", "network traffic"],
            ["firewall", "web application firewall", "waf"],
            ["mitigation", "rate limiting", "traffic filtering", "load balancing", "traffic scrubbing"]
        ],
        [
            ["least privilege", "principle of least privilege", "minimum access"],
            ["access control", "role based access", "rbac"],
            ["permission", "permissions", "authorization", "access rights"],
            ["only necessary access", "need to know", "minimum required access", "restrict access"]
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
    """Match accepted technical concepts, including common equivalent phrases."""
    normalized_answer = normalize_text(answer)
    matched_concepts = []
    missed_concepts = []

    for group in expected_groups:
        found_keyword = None
        for keyword in group:
            normalized_keyword = normalize_text(keyword)
            if not normalized_keyword:
                continue
            pattern = r"\b" + re.escape(normalized_keyword) + r"\b"
            if re.search(pattern, normalized_answer):
                found_keyword = keyword
                break
        if found_keyword:
            matched_concepts.append(group[0])
        else:
            missed_concepts.append(group[0])

    total = len(expected_groups)
    score = (len(matched_concepts) / total) * 100 if total else 0
    return score, matched_concepts, missed_concepts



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

def evaluate_answer_offline(answer, expected_groups):
    """Evaluate concept coverage and modest evidence of explanation, locally."""
    concept_score, matched, missed = evaluate_answer(answer, expected_groups)
    text = normalize_text(answer)
    words = text.split()

    # Explanation indicators are supporting evidence only; they cannot replace
    # technical concepts or award large marks for a long answer.
    explanation_phrases = (
        "because", "for example", "such as", "therefore", "this means",
        "which means", "used to", "helps to", "allows", "in order to",
        "the reason", "for instance"
    )
    has_explanation = any(phrase in text for phrase in explanation_phrases)
    has_example = any(phrase in text for phrase in ("for example", "for instance", "such as"))

    # Score is primarily based on required concepts. Explanation quality adds
    # at most 10 points, and only when the answer contains meaningful concepts.
    explanation_bonus = 0
    if matched and len(words) >= 12 and has_explanation:
        explanation_bonus += 5
    if matched and len(words) >= 18 and has_example:
        explanation_bonus += 5

    score = min(100, round(concept_score * 0.90 + explanation_bonus))

    strengths = []
    improvements = []
    if matched:
        strengths.append("Covered expected concepts: " + ", ".join(matched))
    if has_explanation and len(words) >= 12:
        strengths.append("Explained at least one idea or relationship")
    if has_example and len(words) >= 18:
        strengths.append("Included a practical example")

    if missed:
        improvements.append("Add or clarify these concepts: " + ", ".join(missed))
    if len(words) < 12:
        improvements.append("Explain the key points in a little more detail")
    elif not has_explanation:
        improvements.append("Explain how or why the technical concept works")
    if matched and not has_example:
        improvements.append("Add a relevant example where appropriate")
    if not strengths:
        strengths.append("An answer was provided, but expected technical concepts were not clearly identified")
    if not improvements:
        improvements.append("Continue practising clear explanations and practical examples")

    return score, matched, missed, strengths, improvements



def generate_feedback():
    answers = session.get("answers", [])
    role = session.get("role")
    expected_questions = QUESTIONS.get(role, [])
    expected_keywords = EVALUATION_KEYWORDS.get(role, [])

    # Skip the welcome/introduction response; score technical answers only.
    technical_answers = answers[1:1 + len(expected_questions)]
    technical_scores = []
    missed_answers = []
    detailed_feedback = []
    areas_to_improve = []

    for index, question in enumerate(expected_questions):
        answer = technical_answers[index] if index < len(technical_answers) else ""

        if not answer.strip():
            technical_scores.append(0)
            missed_answers.append({
                "question": question,
                "message": "You did not provide an answer."
            })
            detailed_feedback.append(
                f"Question {index + 1}: No answer was provided. Score: 0%."
            )
            if "Answering all technical questions" not in areas_to_improve:
                areas_to_improve.append("Answering all technical questions")
            continue

        concept_groups = (
            expected_keywords[index]
            if index < len(expected_keywords) else []
        )
        score, matched, missed, strengths, improvements = evaluate_answer_offline(
            answer, concept_groups
        )
        technical_scores.append(score)
        detailed_feedback.append(
            f"Question {index + 1} score: {score}%. "
            f"Strengths: {'; '.join(strengths)}. "
            f"Improvements: {'; '.join(improvements)}."
        )

        for concept in missed:
            if concept not in areas_to_improve:
                areas_to_improve.append(concept)

    overall_score = round(sum(technical_scores) / len(technical_scores)) if technical_scores else 0
    feedback = (
        f"Your overall technical score is {overall_score}%. "
        "This feedback was generated locally using predefined technical concepts "
        "and explanation-quality rules. No paid API or external AI service was used. "
        "The evaluator may not recognise every valid alternative explanation, "
        "so use this result as practice guidance, not as a final hiring decision. "
        + " ".join(detailed_feedback)
    )

    if not areas_to_improve:
        areas_to_improve = [
            "Continue practising role-specific technical questions",
            "Use clear explanations and practical examples"
        ]

    return feedback, areas_to_improve, missed_answers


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