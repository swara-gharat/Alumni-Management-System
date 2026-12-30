
import os
from dotenv import load_dotenv
from google import genai
import time
from google.genai import errors

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Check your .env file."
    )

# Initialize Gemini client
client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.8-flash"


def planner_agent():
    print("\n========== PLANNER AGENT ==========")
    print("Analysing Assignment 5 requirements...\n")

    prompt = """
    You are the Planner Agent in a multi-agent software
    development workflow.

    Project: Alumni Management System
    Existing technology:
    - Python
    - Flask
    - SQLite
    - HTML, CSS and Bootstrap
    - Existing authentication and role-based authorization

    Assignment 5 requires two new services:

    SERVICE 5: MENTORSHIP MANAGEMENT
    - Alumni can offer mentorship.
    - Students can view available mentors.
    - Students can send mentorship requests.
    - Alumni can view and respond to requests.

    SERVICE 6: JOB OPPORTUNITIES
    - Alumni can post job opportunities.
    - Students can browse available jobs.
    - Job details should include title, company,
      description and application information.

    Your tasks:
    1. Analyse both services.
    2. Identify the database tables and fields required.
    3. Identify the Flask routes required.
    4. Define role-based access restrictions.
    5. Suggest the HTML templates required.
    6. Identify validation and security requirements.
    7. Divide the implementation into clear tasks
       for the Developer Agent.

    Important:
    - Preserve existing Assignment 4 functionality.
    - Reuse the existing users and authentication system.
    - Do not unnecessarily modify existing tables.
    - Keep the implementation suitable for a student project.

    Return a clear, structured implementation plan.
    """

    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
            break

        except errors.ServerError as e:
            if attempt == 2:
                raise

            wait_time = 2 ** (attempt + 1)
            print(f"Gemini temporarily unavailable: {e}")
            print(f"Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

    plan = response.text

    print("PLANNER AGENT OUTPUT:\n")
    print(plan)

    os.makedirs("agent_outputs", exist_ok=True)

    with open(
        "agent_outputs/planner_output.txt",
        "w",
        encoding="utf-8"
    ) as file:
        file.write(plan)

    print("\nPlanner output saved successfully.")

    return plan

def developer_agent():
    print("\nDeveloper Agent is working...")

    # Read Planner Agent's output
    with open("agent_outputs/planner_output.txt", "r", encoding="utf-8") as file:
        planner_output = file.read()

    prompt = f"""
You are the Developer Agent in a multi-agent software development workflow.

PROJECT:
Alumni Management System built using Python Flask, SQLite, HTML, CSS and Bootstrap.

EXISTING FUNCTIONALITY:
- User login and registration
- Three roles: Admin, Alumni and Student
- Alumni and student profiles
- Alumni/student search
- Event creation and event registration
- Role-based dashboards

The existing application is working. Do not remove or break existing functionality.

TASK:
Implement two additional services:

1. MENTORSHIP MANAGEMENT
- Alumni can create and update mentor profiles.
- Students can browse available mentors.
- Students can send mentorship requests with a message.
- Alumni can view, accept or reject mentorship requests.
- Students can track the status of their requests.

2. JOB OPPORTUNITIES
- Alumni can create job postings.
- Alumni can edit and delete their own job postings.
- Students can browse and search available jobs.
- Students can view job details and application information.

DATABASE:
The following tables have already been added:
- mentor_profiles
- mentorship_requests
- jobs

Use the existing database connection and SQLite database.
Do not recreate or delete existing tables.

PLANNER AGENT OUTPUT:
{planner_output}

INSTRUCTIONS:
1. Follow the Planner Agent's proposed architecture.
2. Generate Flask routes and the required HTML templates.
3. Apply role-based access control.
4. Validate user inputs.
5. Use parameterized SQL queries.
6. Check ownership before editing or deleting records.
7. Keep the implementation simple and compatible with the existing project.
8. Do not rewrite the entire existing app.py.
9. Clearly separate code by filename.
10. Explain where each new code section should be added.

IMPORTANT DATABASE CONSTRAINTS:

Follow the actual database.py schema, even if the Planner Agent's
suggested schema differs.

- mentor_profiles.expertise_area stores mentor expertise.
- mentorship_requests.mentor_id references users.id.
- mentorship_requests.student_id references users.id.
- jobs does not have a requirements column.
- Use application_info for job application instructions.

Do not generate database migrations or modify existing table structures.

Return the implementation with clear filenames and code blocks.
"""

    import time
    from google.genai.errors import ServerError

    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
            break

        except ServerError as e:
            if attempt < 2:
                wait_time = 2 ** (attempt + 1)
                print(f"Gemini temporarily unavailable. Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                raise

    if response is None or not response.text:
        raise Exception("Developer Agent could not generate an output.")

    os.makedirs("agent_outputs", exist_ok=True)

    with open("agent_outputs/developer_output.txt", "w", encoding="utf-8") as file:
        file.write(response.text)

    print("Developer Agent completed successfully!")
    print("Output saved in agent_outputs/developer_output.txt")


def test_agent():
    print("\n========== TEST AGENT ==========")
    print("Analysing implementation...\n")

    # Read previous agents' outputs
    with open(
        "agent_outputs/planner_output.txt",
        "r",
        encoding="utf-8"
    ) as file:
        planner_output = file.read()

    with open(
        "agent_outputs/developer_output.txt",
        "r",
        encoding="utf-8"
    ) as file:
        developer_output = file.read()

    prompt = f"""
You are the Test Agent in a multi-agent software
development workflow.

PROJECT: Alumni Management System
TECHNOLOGY: Python, Flask, SQLite, HTML, Bootstrap.

PLANNER AGENT OUTPUT:
{planner_output}

DEVELOPER AGENT OUTPUT:
{developer_output}

The implementation has been integrated into the actual
project and manually tested.

Implemented services:

SERVICE 5: MENTORSHIP MANAGEMENT
- Alumni create and manage mentor profiles.
- Students browse available mentors.
- Students send mentorship requests.
- Alumni accept or reject requests.
- Students track request status.

SERVICE 6: JOB OPPORTUNITIES
- Alumni create, edit and delete their own jobs.
- Students browse and search jobs.
- Students view job details and application information.

Your responsibilities:

1. Analyse whether the implementation addresses all requirements.
2. Identify possible functional and logical errors.
3. Check role-based access requirements.
4. Identify missing input validation.
5. Prepare functional test cases for both services.
6. Include positive and negative test cases.
7. Classify findings as Critical, High, Medium or Low.
8. Suggest corrections for identified problems.

Do not modify any source code.
Do not claim that tests were actually executed.
Distinguish between proposed test cases and verified results.

Return a structured Test Report.
"""

    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
            break

        except errors.ServerError as e:
            if attempt == 2:
                raise

            wait_time = 2 ** (attempt + 1)
            print(f"Gemini temporarily unavailable: {e}")
            print(f"Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

    if response is None or not response.text:
        raise Exception("Test Agent could not generate an output.")

    os.makedirs("agent_outputs", exist_ok=True)

    with open(
        "agent_outputs/test_output.txt",
        "w",
        encoding="utf-8"
    ) as file:
        file.write(response.text)

    print("TEST AGENT OUTPUT:\n")
    print(response.text)

    print("\nTest Agent completed successfully!")
    print("Output saved in agent_outputs/test_output.txt")

    return response.text

def security_agent():
    print("\n========== SECURITY AGENT ==========")
    print("Reviewing application security...\n")

    # Read previous agents' outputs
    with open(
        "agent_outputs/planner_output.txt",
        "r",
        encoding="utf-8"
    ) as file:
        planner_output = file.read()

    with open(
        "agent_outputs/developer_output.txt",
        "r",
        encoding="utf-8"
    ) as file:
        developer_output = file.read()

    with open(
        "agent_outputs/test_output.txt",
        "r",
        encoding="utf-8"
    ) as file:
        test_output = file.read()

    prompt = f"""
You are the Security Agent in a multi-agent
software development workflow.

PROJECT: Alumni Management System
TECHNOLOGY: Python, Flask, SQLite, HTML, Bootstrap.

PLANNER AGENT OUTPUT:
{planner_output}

DEVELOPER AGENT OUTPUT:
{developer_output}

TEST AGENT OUTPUT:
{test_output}

Implemented services:

1. Mentorship Management
   - Mentor profile creation and management.
   - Student mentorship requests.
   - Alumni acceptance and rejection of requests.

2. Job Opportunities
   - Alumni job creation, editing and deletion.
   - Student job browsing and searching.
   - Job details and application information.

Your responsibilities:

1. Review authentication and role-based authorization.
2. Check for possible SQL injection vulnerabilities.
3. Review input validation and data handling.
4. Check ownership verification for editing and deleting.
5. Review access restrictions for students and alumni.
6. Identify possible XSS and CSRF vulnerabilities.
7. Check whether sensitive information could be exposed.
8. Classify vulnerabilities as Critical, High, Medium or Low.
9. Recommend practical security improvements.

Do not modify source code.
Do not claim that a vulnerability has been confirmed
unless supported by the supplied information.

Clearly distinguish between:
- Verified security measures.
- Potential vulnerabilities.
- Areas requiring manual verification.

Return a structured Security Audit Report.
"""

    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
            break

        except errors.ServerError as e:
            if attempt == 2:
                raise

            wait_time = 2 ** (attempt + 1)
            print(f"Gemini temporarily unavailable: {e}")
            print(f"Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

    if response is None or not response.text:
        raise Exception("Security Agent could not generate an output.")

    os.makedirs("agent_outputs", exist_ok=True)

    with open(
        "agent_outputs/security_output.txt",
        "w",
        encoding="utf-8"
    ) as file:
        file.write(response.text)

    print("SECURITY AGENT OUTPUT:\n")
    print(response.text)

    print("\nSecurity Agent completed successfully!")
    print("Output saved in agent_outputs/security_output.txt")

    return response.text


def reviewer_agent():
    print("\n========== REVIEWER AGENT ==========")
    print("Preparing final implementation review...\n")

    # Read outputs from all previous agents
    files = {
        "Planner": "agent_outputs/planner_output.txt",
        "Developer": "agent_outputs/developer_output.txt",
        "Test": "agent_outputs/test_output.txt",
        "Security": "agent_outputs/security_output.txt"
    }

    previous_outputs = {}

    for agent, filename in files.items():
        with open(filename, "r", encoding="utf-8") as file:
            previous_outputs[agent] = file.read()

    prompt = f"""
You are the Reviewer Agent in a multi-agent
software development workflow.

PROJECT: Alumni Management System
TECHNOLOGY: Python, Flask, SQLite, HTML, Bootstrap.

PLANNER AGENT REPORT:
{previous_outputs["Planner"]}

DEVELOPER AGENT REPORT:
{previous_outputs["Developer"]}

TEST AGENT REPORT:
{previous_outputs["Test"]}

SECURITY AGENT REPORT:
{previous_outputs["Security"]}

Your responsibilities:

1. Review the complete development workflow.
2. Check whether both requested services are addressed.
3. Summarize the Developer Agent's implementation.
4. Evaluate the Test Agent's findings.
5. Evaluate the Security Agent's findings.
6. Identify unresolved issues and inconsistencies.
7. Suggest final improvements.
8. Provide an overall assessment of implementation quality.
9. Give a final recommendation:
   - Approved
   - Approved with Improvements
   - Requires Further Work

IMPORTANT:
- Do not claim that code was executed or tested by you.
- Distinguish manual testing evidence from AI analysis.
- Do not invent completed features.
- Do not modify source code.

Return a structured Final Review Report.
"""

    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
            break

        except errors.ServerError as e:
            if attempt == 2:
                raise

            wait_time = 2 ** (attempt + 1)
            print(f"Gemini temporarily unavailable: {e}")
            print(f"Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

    if response is None or not response.text:
        raise Exception("Reviewer Agent could not generate an output.")

    os.makedirs("agent_outputs", exist_ok=True)

    with open(
        "agent_outputs/reviewer_output.txt",
        "w",
        encoding="utf-8"
    ) as file:
        file.write(response.text)

    print("REVIEWER AGENT OUTPUT:\n")
    print(response.text)

    print("\nReviewer Agent completed successfully!")
    print("Output saved in agent_outputs/reviewer_output.txt")

    return response.text

def run_multi_agent_workflow():
    print("\n========== MULTI-AGENT DEVELOPMENT WORKFLOW ==========")

    print("\n[1/5] Running Planner Agent...")
    planner_agent()

    print("\n[2/5] Running Developer Agent...")
    developer_agent()

    print("\n[3/5] Running Test Agent...")
    test_agent()

    print("\n[4/5] Running Security Agent...")
    security_agent()

    print("\n[5/5] Running Reviewer Agent...")
    reviewer_agent()

    print("\n========== WORKFLOW COMPLETED ==========")


if __name__ == "__main__":
    run_multi_agent_workflow()