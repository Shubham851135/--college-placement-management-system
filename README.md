<div align="center">

# 🎓 College Placement Management System

**A role-based web application that digitises campus placements: student registration, company and drive management, eligibility checks, applications, selections, analytics and reports.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?logo=mysql&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-4-FF6384?logo=chartdotjs&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?logo=github&logoColor=white)

[Overview](#2-project-overview) · [Features](#5-key-features) · [Architecture](#8-system-architecture) · [Setup](#13-installation-and-setup) · [Screenshots](#18-screenshots) · [Testing](#22-testing-instructions)

</div>

---

## 📑 Table of Contents

1. [Project Title and Introduction](#1-project-title-and-introduction)
2. [Project Overview](#2-project-overview)
3. [Problem Statement](#3-problem-statement)
4. [Project Objectives](#4-project-objectives)
5. [Key Features](#5-key-features)
6. [User Roles and Responsibilities](#6-user-roles-and-responsibilities)
7. [Technology Stack](#7-technology-stack)
8. [System Architecture](#8-system-architecture)
9. [Project Workflow](#9-project-workflow)
10. [Database Design and Main Models](#10-database-design-and-main-models)
11. [ER Diagram](#11-er-diagram)
12. [Project Folder Structure](#12-project-folder-structure)
13. [Installation and Setup](#13-installation-and-setup)
14. [MySQL Database Configuration](#14-mysql-database-configuration)
15. [Environment Variables](#15-environment-variables)
16. [Database Migrations](#16-database-migrations)
17. [Running the Development Server](#17-running-the-development-server)
18. [Screenshots](#18-screenshots)
19. [Security Features](#19-security-features)
20. [Application Workflow](#20-application-workflow)
21. [Future Enhancements](#21-future-enhancements)
22. [Testing Instructions](#22-testing-instructions)
23. [Contributing](#23-contributing)
24. [Author](#24-author)
25. [License](#25-license)

---

## 1. Project Title and Introduction

**College Placement Management System** is a full-stack Django application built for a college's **Training & Placement Office (TPO)**. It replaces spreadsheets, notice boards and email chains with one system where students register, see the drives they qualify for, apply, and follow their results, while the TPO manages students, companies, drives, interview rounds and final selections, and sees live placement statistics.

- **Repository:** <https://github.com/Shubham851135/--college-placement-management-system>

---

## 2. Project Overview

The system has two logins, **Student** and **TPO**, each with its own dashboard and permissions.

- Students register using their **enrollment number**. The system checks it against a **master list** uploaded by the TPO and activates the account automatically when the details match.
- The TPO creates **companies** and **placement drives**, defines **eligibility criteria** (minimum CGPA, branches, graduation year) and the **interview rounds** of each drive.
- Students apply to drives. The system checks eligibility and the application deadline before accepting an application.
- The TPO tracks applicants, records **round results**, and records the **final decision** (Selected, Rejected or Waiting) with the package offered.
- The TPO dashboard shows **live statistics and charts**, and every report can be exported as **CSV or Excel**.

---

## 3. Problem Statement

Campus placement is usually coordinated with spreadsheets, WhatsApp groups and paper lists. This causes recurring problems:

- Students miss drives or apply to drives they are not eligible for.
- Eligibility is checked by hand, which is slow and error-prone.
- Duplicate applications and inconsistent records.
- No single place to see an applicant's progress through interview rounds.
- A student who receives several offers can be counted more than once in placement statistics.
- Placement reports take hours to compile.

This project solves these problems with a single database-backed system, automatic rule enforcement and dynamic reports.

---

## 4. Project Objectives

- Provide secure, role-based access for students and TPO staff.
- Verify student identity against official college records at registration.
- Automate eligibility checks and enforce placement rules consistently.
- Let the TPO manage companies, drives, interview rounds and selections in one place.
- Give students transparent visibility of their application status and results.
- Calculate placement statistics dynamically from the database and visualise them.
- Export reports in CSV and Excel formats.
- Keep an audit trail of notification emails.

---

## 5. Key Features

### Student features
- Registration with name, email, phone, enrollment number, branch, semester, CGPA and graduation year, verified against the master list (auto-activation on match).
- Email login, profile page, and editing of phone, semester and CGPA.
- Browse placement drives; search by **company, job role, location and minimum salary**.
- See **eligibility with reasons** (CGPA, branch, graduation year, deadline, higher-package rule) before applying.
- Apply to a drive, track the application status, and **withdraw** an application.
- View **interview rounds, round results, remarks** and the **final decision** for each application.
- Dashboard with profile, upcoming drives, recent applications and a **Placed / Not Placed** indicator.
- Email confirmation when applying, and for every status or selection update.

### TPO features
- Dashboard with **8 live statistics** and **5 interactive charts** (auto-refresh every 30 seconds).
- **Master list** management: add, edit, delete, search, filter, and **CSV bulk upload** with row-level error reporting.
- **Companies:** add, edit, view, search and delete.
- **Placement drives:** CTC, location, required skills, eligibility criteria, drive date, application deadline, vacancies, selection process and **custom interview rounds**.
- **Applicants per drive** with status filter and CSV / Excel export.
- Per application: update the **progress status**, enter **round results**, record the **final decision** with CTC offered.
- **Students page:** filter by name, enrollment number, branch, CGPA range, placement status, company and graduation year; view a student's placement history; **activate or deactivate** accounts.
- **Reports** (CSV and Excel): complete student records, company-wise applicants, company-wise selected students, placed students, unplaced students and branch-wise placement.
- **TPO accounts:** create additional TPO logins.

### Business rules enforced by the system

| # | Rule |
|---|------|
| 1 | Only registered, active, logged-in students can apply. |
| 2 | A student can apply to a drive **only once** (a withdrawn application still counts). |
| 3 | Eligibility (CGPA, branch, graduation year) is checked **before** an application is accepted. |
| 4 | Applications close after the drive's deadline date. |
| 5 | A placed student can apply **only to drives offering a higher CTC** than their best offer. |
| 6 | Only the TPO can add companies and drives, and record final results. |
| 7 | A student is counted as **placed once**, even if several companies select them. |
| 8 | Every statistic is calculated dynamically from the database. |

### Dashboard definitions

| Statistic | Definition |
|-----------|------------|
| Registered students | All student profiles |
| Eligible students | Students who meet the criteria (CGPA, branch, batch) of at least one drive; placed students always count |
| Placed students | Unique students with at least one *Selected* application |
| Unplaced students | Registered students minus placed students |
| Participating students | Students with at least one application that is not withdrawn |
| Companies visited | Companies that have at least one drive |
| Placement drives | Total drives |
| Placement percentage | `unique placed students ÷ eligible students × 100` |

Charts: placed vs unplaced (pie), branch-wise placement (bar), company-wise selections (bar), year-wise placement (line) and monthly placement activity (bar).

---

## 6. User Roles and Responsibilities

| Role | Responsibilities |
|------|------------------|
| **Student** | Register, maintain profile details, browse drives, apply, withdraw, track status and results. |
| **TPO** | Maintain the master list, companies and drives; define eligibility and rounds; review applicants; record round results and final decisions; manage student and TPO accounts; view analytics and export reports. |
| **Django superuser** | The first TPO account is created with `createsuperuser`. The Django admin site (`/admin/`) is available to superusers for low-level data inspection. |

> **Note on the "Company" module:** in the current version, companies are **records managed by the TPO** (company profile, drives, applicants, interview rounds and results). There is **no separate company login**. A company portal is listed under [Future Enhancements](#21-future-enhancements).

---

## 7. Technology Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.10+, Django 5.2 |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5, Bootstrap Icons |
| Database | MySQL (SQLite supported for a quick local demo) |
| Database driver | PyMySQL (pure Python, default) or mysqlclient (optional) |
| Authentication | Django authentication system with a custom email-based user model |
| Charts | Chart.js 4 |
| Excel export | openpyxl |
| Configuration | python-decouple (`.env` file) |
| Version control | Git and GitHub |

Python packages (`requirements.txt`): `Django`, `PyMySQL`, `cryptography`, `openpyxl`, `python-decouple`.

---

## 8. System Architecture

The project follows Django's **MVT (Model-View-Template)** pattern, with the business rules (eligibility, placed status, best offer) centralised in a service module so they are written once and reused by views, the dashboard and the reports.

```mermaid
flowchart LR
    subgraph Client["Browser"]
        UI["HTML, CSS, Bootstrap 5, JavaScript, Chart.js"]
    end

    subgraph Django["Django application"]
        URLS["URL routing"] --> VIEWS["Views with role checks (TPO / Student)"]
        VIEWS --> FORMS["Forms and validation"]
        VIEWS --> SERVICES["Business rules - placements/services.py"]
        VIEWS --> STATS["Statistics and report queries"]
        VIEWS --> TEMPLATES["Templates"]
        FORMS --> ORM["Django ORM"]
        SERVICES --> ORM
        STATS --> ORM
        VIEWS --> MAIL["Email notifications"]
    end

    DB[("MySQL database")]
    SMTP["SMTP server or console"]

    UI -->|HTTP request| URLS
    TEMPLATES -->|HTML and JSON response| UI
    ORM --> DB
    MAIL --> SMTP
```

---

## 9. Project Workflow

```mermaid
flowchart TD
    A["TPO adds students to the master list"] --> B["Student registers"]
    B --> C{"Details match the master list?"}
    C -- No --> D["Registration refused"]
    C -- Yes --> E["Account activated and welcome email sent"]
    E --> F["Student logs in"]
    F --> G["Browses placement drives"]
    G --> H{"Eligible and deadline open?"}
    H -- No --> I["Reasons shown, application blocked"]
    H -- Yes --> J["Student applies and receives confirmation email"]
    J --> K["TPO updates status and round results"]
    K --> L{"Final decision"}
    L -- Selected --> M["Student shown as Placed"]
    L -- Rejected --> N["Application closed"]
    L -- Waiting --> K
    M --> O["Dashboard and reports update automatically"]
    N --> O
```

---

## 10. Database Design and Main Models

Tables are normalised and use primary keys, foreign keys, unique constraints and indexes. Django names tables `<app>_<model>` (for example `placements_application`).

| Model | App | Purpose | Key fields |
|-------|-----|---------|------------|
| `User` | accounts | Login account (email is the username) | `email` (unique), `role` (student / tpo), `is_active` |
| `TPOProfile` | accounts | TPO details | `user` (1-1), `name`, `phone`, `designation` |
| `Branch` | students | Fixed list of branches | `code` (unique), `name` |
| `MasterStudent` | students | Official college records used to verify registration | `enrollment_no` (unique), `name`, `branch`, `graduation_year` |
| `StudentProfile` | students | Registered student | `user` (1-1), `enrollment_no` (unique), `branch`, `semester`, `cgpa`, `graduation_year`, `phone` |
| `Company` | companies | Recruiting company | `name` (unique), `description`, `website` |
| `PlacementDrive` | companies | A company's campus drive | `company`, `job_role`, `location`, `ctc`, `min_cgpa`, `eligible_branches` (many-to-many), `graduation_year`, `drive_date`, `deadline`, `vacancies`, `required_skills`, `selection_process` |
| `InterviewRound` | companies | Rounds of a drive | `drive`, `name`, `order`, `date` |
| `Application` | placements | A student's application to a drive | `student`, `drive`, `status`, `applied_at`, `is_eligible` |
| `RoundResult` | placements | Result of one round for one application | `application`, `round`, `result` (pending / cleared / failed), `remarks` |
| `SelectionRecord` | placements | Final decision for an application | `application` (1-1), `status` (selected / rejected / waiting), `ctc_offered`, `decided_by`, `decided_at` |
| `EmailLog` | notifications | Record of every notification email | `to`, `subject`, `success`, `error`, `sent_at` |

**Application statuses:** Applied, Shortlisted, Assessment Completed, Interview Scheduled, Selected, Rejected, Withdrawn.

**Key constraints and indexes**

- `Application`: unique `(student, drive)` prevents duplicate applications; index on `status`.
- `InterviewRound`: unique `(drive, order)`.
- `RoundResult`: unique `(application, round)`.
- `SelectionRecord`: one-to-one with `Application`.
- `PlacementDrive`: indexes on `deadline` and `drive_date`. `StudentProfile` and `MasterStudent`: index on `graduation_year`.
- `Company.drives` and `Application.drive` use `PROTECT`, so a company or drive with dependent records cannot be deleted accidentally.

**Mapping to the original requirement:** Students → `StudentProfile`, Admins → `User` + `TPOProfile`, Companies → `Company`, Placement_Drives → `PlacementDrive`, Applications → `Application`, Interview_Rounds → `InterviewRound` + `RoundResult`, Selection_Records → `SelectionRecord`.

---

## 11. ER Diagram

```mermaid
erDiagram
    USER ||--o| TPO_PROFILE : has
    USER ||--o| STUDENT_PROFILE : has
    USER ||--o{ PLACEMENT_DRIVE : creates
    BRANCH ||--o{ STUDENT_PROFILE : classifies
    BRANCH ||--o{ MASTER_STUDENT : classifies
    BRANCH }o--o{ PLACEMENT_DRIVE : "eligible for"
    COMPANY ||--o{ PLACEMENT_DRIVE : offers
    PLACEMENT_DRIVE ||--o{ INTERVIEW_ROUND : has
    PLACEMENT_DRIVE ||--o{ APPLICATION : receives
    STUDENT_PROFILE ||--o{ APPLICATION : submits
    APPLICATION ||--o{ ROUND_RESULT : has
    INTERVIEW_ROUND ||--o{ ROUND_RESULT : "scored in"
    APPLICATION ||--o| SELECTION_RECORD : "final decision"

    USER {
        bigint id PK
        string email UK
        string role
        boolean is_active
    }
    STUDENT_PROFILE {
        bigint id PK
        bigint user_id FK
        string enrollment_no UK
        bigint branch_id FK
        decimal cgpa
        int graduation_year
    }
    MASTER_STUDENT {
        bigint id PK
        string enrollment_no UK
        bigint branch_id FK
        int graduation_year
    }
    COMPANY {
        bigint id PK
        string name UK
    }
    PLACEMENT_DRIVE {
        bigint id PK
        bigint company_id FK
        decimal ctc
        decimal min_cgpa
        date deadline
    }
    INTERVIEW_ROUND {
        bigint id PK
        bigint drive_id FK
        string name
        int order
    }
    APPLICATION {
        bigint id PK
        bigint student_id FK
        bigint drive_id FK
        string status
    }
    ROUND_RESULT {
        bigint id PK
        bigint application_id FK
        bigint round_id FK
        string result
    }
    SELECTION_RECORD {
        bigint id PK
        bigint application_id FK
        string status
        decimal ctc_offered
    }
```

> `MASTER_STUDENT` is not linked to `STUDENT_PROFILE` by a foreign key: a registration is matched to the master list by enrollment number, name, branch and graduation year.

---

## 12. Project Folder Structure

```text
college-placement-management-system/
├── manage.py
├── requirements.txt
├── .env.example               # template for local configuration (no secrets)
├── .gitignore
├── README.md
│
├── config/                    # project settings, root URLs, WSGI/ASGI
│   ├── __init__.py            # selects the MySQL driver (PyMySQL by default)
│   ├── settings.py
│   └── urls.py
│
├── accounts/                  # custom User model, login, roles, TPO accounts
│   ├── models.py              # User, TPOProfile
│   ├── decorators.py          # @tpo_required, @student_required
│   ├── forms.py, mixins.py, views.py, urls.py
│   └── staff_views.py, staff_urls.py
│
├── students/                  # master list, registration, student pages
│   ├── models.py              # Branch, MasterStudent, StudentProfile
│   ├── forms.py, views.py, urls.py            # student registration and profile
│   ├── master_*.py            # master list CRUD and CSV import
│   ├── filters.py             # TPO student search and filters
│   ├── tpo_views.py, tpo_urls.py
│   └── management/commands/seed_branches.py
│
├── companies/                 # companies, placement drives, interview rounds
│   ├── models.py              # Company, PlacementDrive, InterviewRound
│   ├── forms.py, views.py, urls.py            # companies
│   └── drive_forms.py, drive_views.py, drive_urls.py
│
├── placements/                # applications, round results, selections
│   ├── models.py              # Application, RoundResult, SelectionRecord
│   ├── services.py            # eligibility, best offer, apply rules
│   ├── views.py, detail_views.py, urls.py     # student side
│   ├── manage_forms.py, manage_views.py, manage_urls.py   # TPO side
│   ├── tpo_views.py
│   └── management/commands/seed_data.py       # optional sample data (development only)
│
├── dashboard/                 # TPO dashboard
│   ├── stats.py               # all statistics, computed from the database
│   └── views.py, urls.py      # dashboard page and JSON endpoint for charts
│
├── reports/                   # report queries and CSV / Excel export
│   ├── queries.py, exports.py, views.py, urls.py
│
├── notifications/             # email sending and email log
│   ├── models.py, emails.py, admin.py
│
├── templates/                 # base layout, partials and per-app templates
└── static/css/style.css
```

---

## 13. Installation and Setup

### Prerequisites

- Python **3.10 or newer** ([python.org](https://www.python.org/downloads/))
- **MySQL Server** and MySQL Workbench (or XAMPP) installed and running
- **Git**

### Steps (Windows PowerShell)

**1. Clone the repository** into a folder with a clean name:

```powershell
git clone https://github.com/Shubham851135/--college-placement-management-system.git college-placement-management-system
cd college-placement-management-system
```

**2. Create and activate a virtual environment**

```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

`(venv)` should now appear at the start of your prompt. The `Set-ExecutionPolicy` line only affects the current PowerShell window.

**3. Install the dependencies**

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

> Using `python -m pip` works on every machine. On some Windows PCs, security policies block `pip.exe` but allow Python itself.

**4. Create your `.env` file**

```powershell
Copy-Item .env.example .env
```

Generate a secret key and paste it into `.env` as `SECRET_KEY`:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Then continue with [MySQL configuration](#14-mysql-database-configuration), [environment variables](#15-environment-variables) and [migrations](#16-database-migrations).

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

### Quick demo without MySQL

Set `DB_ENGINE=sqlite` in `.env` to run the project on a local SQLite file. Everything else works the same.

---

## 14. MySQL Database Configuration

Open **MySQL Workbench**, connect to your local server (usually as `root`), open a new SQL tab and run:

```sql
CREATE DATABASE placement_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER 'placement_user'@'localhost' IDENTIFIED BY 'ChooseAStrongPasswordHere';

GRANT ALL PRIVILEGES ON placement_db.* TO 'placement_user'@'localhost';
GRANT ALL PRIVILEGES ON `test\_placement\_db`.* TO 'placement_user'@'localhost';

FLUSH PRIVILEGES;
```

- The first `GRANT` gives the application access to its database.
- The second `GRANT` lets Django create a temporary database when you run the tests.
- Use the same user name, password and database name in your `.env` file.

**If PyMySQL cannot authenticate** (an error mentioning `cryptography` or `caching_sha2_password`), either run `python -m pip install cryptography` or switch the user to the classic authentication plugin:

```sql
ALTER USER 'placement_user'@'localhost' IDENTIFIED WITH mysql_native_password BY 'ChooseAStrongPasswordHere';
```

---

## 15. Environment Variables

Never commit the real `.env` file. Commit only `.env.example`.

**`.env.example`**

```ini
# Copy this file to .env and fill in your own values. Never commit .env to GitHub.
SECRET_KEY=change-me-generate-a-long-random-string
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
# Needed when DEBUG=False and the site is served over HTTPS
CSRF_TRUSTED_ORIGINS=

# Database: mysql (default) or sqlite (quick demo without MySQL)
DB_ENGINE=mysql
# pymysql (default, pure Python) or mysqlclient (requires: python -m pip install mysqlclient)
DB_DRIVER=pymysql
DB_NAME=placement_db
DB_USER=placement_user
DB_PASSWORD=your-database-password
DB_HOST=127.0.0.1
DB_PORT=3306

# Email: console (prints emails in the terminal) or smtp (sends real emails)
EMAIL_MODE=console
DEFAULT_FROM_EMAIL=Placement Cell <yourgmail@gmail.com>
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=yourgmail@gmail.com
# Gmail requires an App Password (Google Account > Security > 2-Step Verification > App passwords)
EMAIL_HOST_PASSWORD=your-app-password

# Production only (DEBUG=False): redirect HTTP to HTTPS
SECURE_SSL_REDIRECT=True
```

| Variable | Purpose |
|----------|---------|
| `SECRET_KEY` | Django's cryptographic key. Required. Keep it private. |
| `DEBUG` | `True` for development, `False` in production. |
| `ALLOWED_HOSTS` | Comma-separated host names the site may serve. |
| `CSRF_TRUSTED_ORIGINS` | HTTPS origins trusted for form posts in production. |
| `DB_ENGINE` | `mysql` (default) or `sqlite`. |
| `DB_DRIVER` | `pymysql` (default) or `mysqlclient`. |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | MySQL connection details. |
| `EMAIL_MODE` | `console` prints emails in the terminal; `smtp` sends them. |
| `DEFAULT_FROM_EMAIL`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | SMTP settings (used when `EMAIL_MODE=smtp`). |
| `SECURE_SSL_REDIRECT` | Redirect HTTP to HTTPS when `DEBUG=False`. |

### Recommended `.gitignore`

```gitignore
# Python
venv/
__pycache__/
*.pyc

# Secrets and local data
.env
db.sqlite3

# Django
staticfiles/

# Editors
.idea/
.vscode/
```

---

## 16. Database Migrations

With `(venv)` active and your `.env` configured:

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py seed_branches
python manage.py createsuperuser
```

| Command | What it does |
|---------|--------------|
| `makemigrations` | Creates migration files for any model changes. If the repository already contains the `migrations/` folders, this reports "No changes detected", which is fine. |
| `migrate` | Creates or updates the database tables. |
| `seed_branches` | Creates the fixed branch list (CSE, IT, ECE, ME, CE, EE). Safe to run more than once. |
| `createsuperuser` | Creates the first account. It receives the **TPO** role automatically; you log in with its email and password. |

### Optional: load sample data (development only)

```powershell
python manage.py seed_data            # sample students, companies, drives, applications and selections
python manage.py seed_data --clear    # removes the sample data again
```

Sample students use the e-mail pattern `studentNN@sample.test`; the command prints the sample password when it finishes. It refuses to run when `DEBUG=False`.

---

## 17. Running the Development Server

```powershell
python manage.py runserver
```

Open <http://127.0.0.1:8000/> and log in with the superuser account you created.

| URL | Page |
|-----|------|
| `/login/` | Login (students and TPO) |
| `/student/register/` | Student registration |
| `/student/` | Student dashboard |
| `/student/drives/` | Browse and apply to drives |
| `/student/applications/` | My applications |
| `/student/profile/` | My profile |
| `/tpo/` | TPO dashboard and charts |
| `/tpo/students/` | Student search and management |
| `/tpo/master-list/` | Master list management |
| `/tpo/companies/` | Companies |
| `/tpo/drives/` | Placement drives and applicants |
| `/tpo/reports/` | Reports and export |
| `/tpo/staff/` | TPO accounts |
| `/admin/` | Django admin (superuser) |

---

## 18. Screenshots

> 📸 **Add your own screenshots** to a `docs/screenshots/` folder, then uncomment the matching image line below. These are placeholders only.

| Screen | Placeholder |
|--------|-------------|
| Login page | `docs/screenshots/login.png` |
| Student registration | `docs/screenshots/register.png` |
| Student dashboard | `docs/screenshots/student-dashboard.png` |
| Drive list with eligibility | `docs/screenshots/student-drives.png` |
| Application details with round results | `docs/screenshots/application-detail.png` |
| TPO dashboard and charts | `docs/screenshots/tpo-dashboard.png` |
| Manage application (status, rounds, decision) | `docs/screenshots/manage-application.png` |
| Students search and filters | `docs/screenshots/students.png` |
| Master list and CSV upload | `docs/screenshots/master-list.png` |
| Reports and export | `docs/screenshots/reports.png` |

<!--
![Login page](docs/screenshots/login.png)
![Student dashboard](docs/screenshots/student-dashboard.png)
![TPO dashboard](docs/screenshots/tpo-dashboard.png)
-->

---

## 19. Security Features

- **Password hashing** using Django's built-in password hashers, plus Django's password validators on registration.
- **Role-based access control:** every TPO page is protected by `@tpo_required` and every student page by `@student_required`. Anonymous users are redirected to login; a user with the wrong role receives a 403 page.
- **Data isolation:** students can only open their own applications; other students' records return 404.
- **CSRF protection** on every form; all actions that change data are **POST-only**.
- **Secure session management:** 2-hour sessions, `HttpOnly` cookies, sessions end when the browser closes.
- **SQL injection protection** by using the Django ORM for all queries.
- **Input validation** on all forms and on CSV uploads (type, size and per-row checks; all-or-nothing import).
- **Export hardening:** cells that start with `=`, `+`, `-` or `@` are neutralised so exported CSV and Excel files cannot execute spreadsheet formulas.
- **Open-redirect protection** on redirects that accept a `next` value.
- **Secrets kept out of the code:** configuration is read from `.env`, which is git-ignored.
- **Production hardening** when `DEBUG=False`: secure cookies, HTTPS redirect, content-type sniffing protection and clickjacking protection.
- **Inactive accounts cannot log in**, so the TPO can deactivate a student account at any time.

---

## 20. Application Workflow

### Student workflow

1. **Register.** The student enters their details. The system compares the enrollment number, name, branch and graduation year with the master list. A match creates and activates the account and sends a welcome email; otherwise registration is refused.
2. **Log in** with email and password.
3. **Browse drives.** Search by company, role, location or minimum salary. Each drive shows *Eligible*, *Not eligible*, *Closed* or the student's current application status.
4. **Open a drive.** The detail page shows the package, rounds, selection process and the eligibility criteria. If the student is not eligible, the exact reasons are listed.
5. **Apply.** The system re-checks the deadline, duplicate applications and eligibility, creates the application and sends a confirmation email.
6. **Track progress.** *My Applications* shows the status; the details page shows each round's result, remarks and the final decision.
7. **Withdraw** if needed (while the application is still in progress).

### TPO workflow

1. **Prepare the master list.** Add students one by one or upload a CSV (`enrollment_no, name, branch, graduation_year`).
2. **Add companies and drives.** Set the package, location, eligibility (minimum CGPA, branches, graduation year), dates, vacancies and the interview rounds.
3. **Review applicants** for each drive and filter by status.
4. **Manage each application:**
   - update the progress status (Applied, Shortlisted, Assessment Completed, Interview Scheduled);
   - enter each round's result (Pending, Cleared, Failed) with remarks;
   - record the final decision (**Selected**, **Rejected** or **Waiting**) and the CTC offered.
   Each update emails the student.
5. **Monitor** the dashboard, search students, manage accounts, and **export reports**.

### Company workflow

In the current version, a company is represented by a **Company record and its Placement Drives**, managed by the TPO: the TPO maintains the company profile, defines the drive and its rounds, and reviews that company's applicants and selected students (also available as company-wise CSV / Excel reports). There is no separate company login yet.

---

## 21. Future Enhancements

These are ideas for future versions and are **not part of the current release**:

- A dedicated **company portal** with its own login, limited to that company's applicants and interview rounds.
- Student **resume upload** and a downloadable profile/CV.
- **In-app notifications** and SMS or WhatsApp alerts.
- **Interview scheduling** with calendar invitations.
- A **REST API** (Django REST Framework) for a mobile app or a React front end.
- **PDF reports** and printable offer summaries.
- Multi-college support with separate TPO teams.
- **Docker** setup and CI/CD pipeline.
- Role for faculty coordinators with read-only analytics.

---

## 22. Testing Instructions

Run the automated tests (the MySQL user needs the `test_placement_db` grant from [step 14](#14-mysql-database-configuration), or use `DB_ENGINE=sqlite`):

```powershell
python manage.py test
```

Run one test module or one class:

```powershell
python manage.py test placements
python manage.py test placements.tests.ApplicationRuleTests
```

**What the tests cover**

- Eligibility checks (CGPA, branch, graduation year).
- Application rules: duplicate applications, deadline, withdrawn applications, and the **higher-CTC rule** for placed students.
- Dashboard statistics, including that a student selected by several companies is counted **once**.
- Role-based access control and data isolation between students.
- The TPO workflow: status updates, round results, final decisions, reopening a decision, and notification emails.

<!-- If students/tests.py and reports/tests.py exist in your repository, add here: registration and master-list tests, report exports, filters, and a smoke test that opens every page. -->

**Manual testing checklist**

1. Add a student to the master list, then register that student (and try a mismatched name, which must be refused).
2. Create a company and a drive with rounds and eligibility criteria.
3. Log in as the student, apply, and confirm a second application to the same drive is impossible.
4. As the TPO, shortlist the student, record round results and mark the student *Selected*.
5. Check the student dashboard shows **Placed**, and that drives with a lower package are now blocked.
6. Confirm the TPO dashboard numbers and charts changed, and download a CSV and an Excel report.

---

## 23. Contributing

Contributions, issues and suggestions are welcome.

1. **Fork** the repository and clone your fork.
2. Create a branch from `main`:
   ```powershell
   git checkout -b feature/short-description
   ```
3. Make your changes. Keep business rules in `placements/services.py`, keep views thin, and add or update tests.
4. Run the tests and the system check:
   ```powershell
   python manage.py check
   python manage.py test
   ```
5. Commit with a clear message (for example `feat: add resume upload` or `fix: handle empty branch filter`):
   ```powershell
   git add .
   git commit -m "feat: short description"
   git push origin feature/short-description
   ```
6. Open a **Pull Request** describing what changed and why.

**Guidelines:** never commit `.env`, passwords or database files; follow the existing code style; one feature or fix per pull request.

---

## 24. Author

**Shubham Kumar**

- GitHub: [@Shubham851135](https://github.com/Shubham851135)
- LinkedIn: `<add your LinkedIn profile URL>`
- Email: `<add your public contact email>`

<!-- Optional: add one line about your degree, college and graduation year. -->

If this project helped you, please consider giving the repository a ⭐.

---

## 25. License

This project is released under the **MIT License**. Add a `LICENSE` file to the repository root (on GitHub: *Add file → Create new file → name it `LICENSE` → choose the MIT template*). If you prefer a different license, update this section.
