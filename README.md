# Alumni Management System

A role-based web application built with Flask and SQLite to connect
students, alumni, and administrators. The system supports alumni
discovery, event management, mentorship requests, and job opportunities.

## Features

### Authentication and Role-Based Access

-   User login and logout.
-   Separate access for students, alumni, and administrators.
-   Passwords stored as hashes.
-   Role-based restrictions for protected pages and actions.

### Alumni and Student Directory

-   Search and browse alumni and student profiles.
-   View profile information through the directory.

### Event Management

-   Administrators can create events.
-   Event dates are validated so events cannot be created for past
    dates.
-   Users can browse events and register.

### Mentorship Management

-   Alumni can create and manage mentor profiles.
-   Students can browse available mentors.
-   Students can submit mentorship requests.
-   Alumni can view incoming requests and accept or reject them.
-   Students can view the status of their requests.
-   Duplicate requests are prevented.

### Job Opportunities

-   Alumni can create job and internship posts.
-   Alumni can edit or delete their own posts.
-   Students can browse and search active opportunities.
-   Job details include the description and application information.
-   Students do not have permission to create job posts.

### Dashboard Navigation

-   Student and alumni dashboards provide direct links to mentorship and
    job sections.
-   Available dashboard actions depend on the user's role.

## Technology Stack

-   **Backend:** Python, Flask
-   **Database:** SQLite
-   **Frontend:** HTML, CSS, Bootstrap 5, Jinja2 templates
-   **Multi-agent workflow:** Google Gemini API, `google-genai`
-   **Configuration:** `python-dotenv`

## Project Structure

``` text
Alumni-Management-System/
├── app.py
├── database.py
├── agents.py
├── templates/
│   ├── mentorship/
│   │   ├── mentors_list.html
│   │   ├── mentor_profile.html
│   │   └── requests.html
│   └── jobs/
│       ├── job_list.html
│       ├── job_form.html
│       └── job_details.html
├── agent_outputs/
│   ├── planner_output.txt
│   ├── developer_output.txt
│   ├── test_output.txt
│   ├── security_output.txt
│   └── reviewer_output.txt
├── .env
└── requirements.txt
```

The templates directory also contains the application's other page
templates. The `.env` file is local configuration and must not be
committed.

## Setup and Installation

### 1. Clone the repository

``` bash
git clone https://github.com/swara-gharat/Alumni-Management-System.git
cd Alumni-Management-System
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

``` powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

``` cmd
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

If the project dependency file does not include the multi-agent
packages, install:

``` bash
pip install google-genai python-dotenv
```

### 4. Configure environment variables

Create a `.env` file in the project root and add your Gemini API key:

``` env
GEMINI_API_KEY=your_gemini_api_key
```

Keep the actual API key private. Do not commit the `.env` file to
GitHub.

### 5. Run the Flask application

``` bash
python app.py
```

Open the local address printed in the terminal by Flask (commonly
`http://127.0.0.1:5000/`).

## Multi-Agent Development Workflow

The project includes a sequential multi-agent workflow in `agents.py`:

1.  **Planner Agent** -- analyses the requested services and prepares an
    implementation plan.
2.  **Developer Agent** -- proposes implementation changes based on the
    plan.
3.  **Test Agent** -- reviews requirements and code and prepares
    test-related findings.
4.  **Security Agent** -- reviews security controls and identifies
    potential risks.
5.  **Reviewer Agent** -- reviews the preceding outputs and provides an
    overall assessment.

Run the workflow from the project root:

``` bash
python agents.py
```

The five agent reports are written to the `agent_outputs/` directory.

**Note:** The generated Test Agent report includes static analysis and
test-case specifications; it should not be interpreted as proof that all
listed test cases were dynamically executed. The application's manually
performed feature checks are separate from the agent's static review.

## Main Routes

  -----------------------------------------------------------------------------------
  Area                    Route                               Purpose
  ----------------------- ----------------------------------- -----------------------
  Mentorship              `/mentorship/mentors`               Browse available
                                                              mentors

  Mentorship              `/mentorship/profile`               Create or manage a
                                                              mentor profile

  Mentorship              `/mentorship/request/<mentor_id>`   Send a mentorship
                                                              request

  Mentorship              `/mentorship/requests`              View mentorship
                                                              requests

  Jobs                    `/jobs`                             Browse active job
                                                              opportunities

  Jobs                    `/jobs/create`                      Create a job post
                                                              (alumni access)

  Jobs                    `/jobs/<job_id>`                    View job details

  Jobs                    `/jobs/edit/<job_id>`               Edit an owned job post

  Jobs                    `/jobs/delete/<job_id>`             Delete an owned job
                                                              post
  -----------------------------------------------------------------------------------

Access to routes is controlled by authentication, role, and ownership
checks where applicable.

## Security Notes

-   Passwords are hashed rather than stored as plain text.
-   Database operations use parameterized queries in the implemented
    application paths.
-   Role and ownership checks restrict protected operations.
-   Jinja2 template autoescaping helps protect rendered content.
-   The multi-agent security report identifies areas for further review,
    including CSRF protection, input validation, request-state
    validation, and deployment configuration. These should be verified
    before production deployment.

## Repository

GitHub: https://github.com/swara-gharat/Alumni-Management-System

## Project Status

The mentorship management and job opportunities services, the five-agent
workflow, and dashboard navigation enhancements have been implemented
and pushed to the `main` branch.
