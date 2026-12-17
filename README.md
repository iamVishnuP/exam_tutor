# Exam Tutor — Backend

A REST API backend for an online **exam tutoring platform** where tutors create assessments, students take and submit them, and answers are graded either by an AI model (Google Gemini) or manually by a tutor. Results are then compiled and published to students.

Built with **Django** and **Django REST Framework**, using token-based authentication and role-based permissions (`tutor` / `student`).

---

## Features

- **Role-based accounts** — custom user model with `tutor` and `student` roles, plus dedicated profile models for each.
- **Token authentication** — sign up and exchange credentials for an auth token.
- **Assessment management** — tutors create assessments with batch, exam date, duration, and start/end times.
- **Question management** — ordered questions per assessment with marks and optional explanations.
- **Submissions** — students start a submission per assessment and submit it when finished.
- **Answers** — students record answers per question within a submission.
- **Dual evaluation** — each answer can be evaluated by an AI (Gemini) or by a tutor, storing marks, feedback, and reasoning.
- **Results** — aggregate a submission into a result with total marks, maximum marks, and percentage; publish it to the student.
- **Email notifications** — welcome email sent to students on account creation.
- **API hardening** — authentication, per-role throttling, and pagination configured out of the box.

---

## Tech Stack

| Layer            | Technology                                             |
| ---------------- | ------------------------------------------------------ |
| Framework        | Django 6.x                                             |
| API              | Django REST Framework                                  |
| Auth             | DRF Token Authentication                               |
| AI Evaluation    | Google Gemini (`google-genai`)                         |
| Database         | SQLite (development)                                   |
| Config           | `python-dotenv`                                        |
| Middleware       | `django-cors-headers`                                  |
| Email            | Gmail SMTP                                             |

---

## Project Structure

```
backend/exam_tutor_backend/
├── exam_tutor_backend/     # Project config (settings, urls, wsgi/asgi)
├── accounts/               # Custom User, Tutor/Student profiles, auth & permissions
├── assesment_management/   # Assessments created by tutors
├── question_management/    # Questions belonging to assessments
├── submission_management/  # Student submissions per assessment
├── answer_management/      # Student answers per question
├── evaluation_management/  # AI (Gemini) & tutor evaluation logic
├── result_management/      # Compiled and published results
├── manage.py
└── .env                    # Local secrets (NOT committed)
```

### Domain Model

```
User (role: tutor | student)
 ├── TutorProfile
 └── StudentProfile

Assesment (by tutor)
 └── Question (ordered, with marks)
      └── Answer ← belongs to Submission & Question
           └── Evaluation (ai | tutor)

Submission (student × assessment, unique)
 └── Result (total / maximum / percentage, publishable)
```

---

## Getting Started

### Prerequisites

- Python 3.12+
- pip

### 1. Clone and enter the project

```bash
git clone https://github.com/iamVishnuP/exam_tutor.git
cd exam_tutor
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv exam_env

# Windows
exam_env\Scripts\activate

# macOS / Linux
source exam_env/bin/activate
```

```bash
pip install django djangorestframework django-cors-headers python-dotenv google-genai
```

### 3. Configure environment variables

Create a `.env` file in the project root (next to `manage.py`):

```env
SECRET_KEY=your-django-secret-key
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-gmail-app-password
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-3.5-flash-lite
```

> `EMAIL_HOST_PASSWORD` must be a Gmail **App Password**, not your account password.

### 4. Apply migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create an admin user (optional)

```bash
python manage.py createsuperuser
```

### 6. Run the development server

```bash
python manage.py runserver
```

The API is now available at `http://127.0.0.1:8000/`. Django admin is at `/admin/`.

---

## API Reference

Base URL: `http://127.0.0.1:8000/`

### Authentication

| Method | Endpoint       | Description                          |
| ------ | -------------- | ------------------------------------ |
| POST   | `/token/`      | Obtain an auth token from credentials |

Send the token in requests as `Authorization: Token <token>`.

### Accounts

| Method     | Endpoint             | Role    | Description                    |
| ---------- | -------------------- | ------- | ------------------------------ |
| POST       | `/tutor/signup/`     | Public  | Register a tutor               |
| GET / PUT  | `/tutor/profile/`    | Tutor   | View / update tutor profile    |
| POST       | `/student/signup/`   | Public  | Register a student             |
| GET / PUT  | `/student/profile/`  | Student | View / update student profile  |

### Assessments & Questions

| Method                  | Endpoint                          | Role   | Description                     |
| ----------------------- | --------------------------------- | ------ | ------------------------------- |
| GET / POST              | `/tutor/assesments/`              | Tutor  | List / create assessments       |
| GET / PUT / DELETE      | `/tutor/assesments/<pk>/`         | Tutor  | Retrieve / update / delete      |
| POST                    | `/assessment/<pk>/questions/`     | Tutor  | Add a question to an assessment |
| GET / PUT / DELETE      | `/questions/<pk>/`                | Tutor  | Retrieve / update / delete      |

### Submissions & Answers

| Method             | Endpoint                                                              | Role    | Description                     |
| ------------------ | --------------------------------------------------------------------- | ------- | ------------------------------- |
| GET                | `/student/submissions/`                                               | Student | List own submissions            |
| GET                | `/student/submissions/<pk>/`                                          | Student | Retrieve a submission           |
| POST               | `/student/assessments/<pk>/submission/`                               | Student | Start a submission              |
| POST               | `/student/submissions/<pk>/submit/`                                   | Student | Finalize a submission           |
| GET                | `/student/submissions/<pk>/answers/`                                  | Student | List answers for a submission   |
| POST               | `/student/submissions/<sid>/questions/<qid>/answer/`                  | Student | Create an answer                |
| GET / PUT / DELETE | `/student/submissions/<sid>/answers/<pk>/`                            | Student | Manage a specific answer        |

### Evaluation

| Method            | Endpoint                                | Role   | Description                     |
| ----------------- | --------------------------------------- | ------ | ------------------------------- |
| POST              | `/answers/<answer_id>/ai-evaluation/`   | —      | AI-evaluate an answer (Gemini)  |
| POST              | `/answers/<answer_id>/tutor-evaluation/`| Tutor  | Manually evaluate an answer     |
| GET / PUT         | `/evaluations/<pk>/`                    | —      | Retrieve / update an evaluation |

### Results

| Method | Endpoint                          | Role    | Description                    |
| ------ | --------------------------------- | ------- | ------------------------------ |
| POST   | `/submission/<pk>/results/`       | Tutor   | Generate a result              |
| GET    | `/results/`                       | —       | List results                   |
| GET    | `/result/<pk>/`                   | —       | Retrieve a result              |
| POST   | `/results/<pk>/publish/`          | Tutor   | Publish a result to the student|

---

## Configuration Notes

Key settings in [settings.py](file:///c:/Users/Vishnu%20P/Desktop/dev_exam_tutor_live/backend/exam_tutor_backend/exam_tutor_backend/settings.py):

- `AUTH_USER_MODEL = "accounts.User"` — custom user with `role` and `phone`.
- **Throttling** — `anon: 10/day`, `user: 100/minute`.
- **Pagination** — 5 items per page.
- **CORS** — enabled via `corsheaders` middleware.
- **Time zone** — `Asia/Kolkata`.

---

## How AI Evaluation Works

`evaluation_management/services.py` sends the question, a reference answer, the student's answer, and the maximum marks to a Gemini model, requesting a JSON response with `marks_awarded`, `feedback`, and `reasoning`. The parsing result is stored as an `Evaluation` record linked to the answer.

---

## Roadmap / Notes

- Replace SQLite with PostgreSQL for production.
- Move secrets out of local `.env` and into a secure secret manager.
- Add automated tests for the evaluation and result workflows.
