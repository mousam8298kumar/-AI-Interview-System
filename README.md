# AI-Based Interview Evaluation System

## Project Overview

The AI-Based Interview Evaluation System is a web-based application developed using Python and Flask. It is designed to conduct structured, role-based interviews, collect candidate information, evaluate interview responses and generate automated feedback.

The system provides a simple interview experience through a web interface. Candidates can select their preferred technical role, answer interview questions and receive performance feedback based on their responses and engagement scores.

## Technologies Used

- **Programming Language:** Python
- **Backend Framework:** Flask
- **Frontend:** HTML and CSS
- **Database:** SQLite
- **Session Management:** Flask-Session
- **Development Environment:** Visual Studio Code
- **Version Control:** Git and GitHub

## Key Features

- Candidate information collection.
- Role-based technical interview questions.
- Structured interview process.
- Question-specific keyword-based answer evaluation.
- Engagement-based scoring.
- Automated performance feedback.
- Identification of unanswered questions.
- Candidate information storage using SQLite.
- Server-side session management.
- Simple and user-friendly web interface.

## Supported Interview Roles

The system provides interview questions for seven technical roles:

1. Software Engineer
2. Data Analyst
3. Full Stack Developer
4. Frontend Developer
5. AI Engineer
6. DevOps Engineer
7. Cybersecurity Analyst

## Evaluation Method

The system evaluates candidate responses using a rule-based approach.

- Checks for expected technical keywords in answers.
- Calculates technical keyword coverage.
- Considers candidate engagement scores.
- Combines technical and engagement scores to generate an overall performance score.
- Provides question-wise feedback and identifies concepts that need improvement.

**Note:** The current evaluation mechanism uses predefined keywords and rules. It does not use a trained machine learning model or an external generative AI API.

## Project Structure

```text
AI-INTERVIEW/
│
├── static/
│   ├── background.jpg
│   └── styles.css
│
├── templates/
│   ├── index.html
│   ├── interview.html
│   └── feedback.html
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_LINK
```

### 2. Open the Project Folder

```bash
cd AI-INTERVIEW
```

### 3. Create a Virtual Environment (Optional)

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Application

```bash
python app.py
```

### 6. Open the Application

Open the following address in your web browser:

```text
http://127.0.0.1:5000
```

## Database

The application uses SQLite to store candidate information, including:

- Candidate name
- Age
- Mobile number
- Interview role
- Generated feedback

The database is created automatically when the application runs.

## Future Enhancements

- Integration with an AI language model for semantic answer evaluation.
- Improved technical answer assessment.
- Detailed interview performance reports.
- Additional interview roles and question categories.
- Enhanced candidate analytics.

## Author

**Mausam Kumar Ray**

MCA Student  
Garden City University  
Expected Graduation: 2027