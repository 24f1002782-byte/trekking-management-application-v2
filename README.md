# Trekking Management Application (TMA) - V2

A role-based web application for managing trekking activities. Admins create and manage treks, trek staff manage their assigned treks, and trekkers browse, book and track their treks.

The application also uses Celery and Redis for background jobs, including daily trek reminders, monthly Admin activity reports and CSV exports of booking history.

**This project is configured to run on Windows using PowerShell and Memurai.** Docker, Ubuntu and WSL are not required.

---

## Table of Contents

1. Features
2. Tech Stack
3. Project Structure
4. Prerequisites
5. One-Time Setup
6. Mail Server Configuration
7. Running the Project on Windows
8. Default Login and Demo Flow
9. Background Jobs
10. Redis Cache
11. Stopping the Project
12. Troubleshooting
13. Git and Secret Files

---

## 1. Features

### Admin

- Dashboard showing total treks, users, trek staff and bookings.
- Create, update and delete trekking routes.
- Add and manage trek staff.
- Assign staff members to treks.
- View and manage users, staff and treks.
- Search treks, staff and users by name or ID.
- Blacklist and whitelist users and staff.
- View all bookings and trekking history.
- View trekking statistics and reports.

### Trek Staff

- Staff accounts are created by the Admin.
- Access only the treks assigned to them.
- Dashboard showing assigned treks and participant counts.
- Update available slots and trek status.
- Manage participant lists.
- Mark treks as Started, Ongoing or Completed.

### User (Trekker)

- Self-registration and login.
- Update profile information.
- Browse approved and open treks.
- Search and filter treks by difficulty, location and duration.
- Book treks and track booking status.
- Cancel bookings before the trek starts.
- View trekking history.
- Export trekking history as CSV.

### Business Rules

- No overbooking beyond available slots.
- Booking is allowed only when the trek status is Open.
- Duplicate bookings for the same trek are prevented.
- Only the assigned staff member can manage a trek.
- Users can view only their own bookings and history.
- Blacklisted users and staff cannot log in.

### Backend Jobs (Celery + Redis)

- **Daily reminders:** Send reminders to trekkers about upcoming booked treks.
- **Monthly activity report:** Generate an HTML activity report and email it to the Admin.
- **CSV export:** Generate a user's trekking history as a CSV file and notify the user when it is ready.

### Performance

- Trek listing data is cached in Redis.
- Cache expiry is 60 seconds.
- Cache is refreshed or cleared when relevant trek or booking information changes.

---

## 2. Tech Stack

| Layer | Technology |
|---|---|
| Backend API | Flask (Python) |
| Frontend | Vue 3 |
| Frontend development server | Vite |
| Styling | Bootstrap 5 |
| Database | SQLite |
| ORM | SQLAlchemy |
| Authentication | Flask-JWT-Extended |
| Cache | Redis-compatible Memurai |
| Background jobs | Celery |
| Task scheduler | Celery Beat |
| Message broker | Redis / Memurai |
| Email service | Gmail SMTP |

---

## 3. Project Structure

```text
milestone-10-final-no-emoji-icons/
│
├── .gitignore
│
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── seed_admin.py
│   ├── cache.py
│   ├── celery_app.py
│   ├── tasks.py
│   ├── mailer.py
│   ├── run_jobs_now.py
│   ├── send_test_email.py
│   ├── check_setup.py
│   ├── requirements.txt
│   │
│   ├── models/
│   │
│   ├── routes/
│   │
│   ├── venv/
│   ├── mail_settings.ps1
│   ├── instance/
│   └── outbox/
│
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    │
    └── src/
        ├── App.vue
        ├── main.js
        ├── api.js
        ├── menus.js
        ├── pages.js
        ├── style.css
        │
        └── components/
```

The `venv`, `mail_settings.ps1`, database and generated output folders are local runtime files and should not be committed to Git.

---

## 4. Prerequisites

Install the following software on Windows:

| Software | Requirement |
|---|---|
| Operating System | Windows 10 or Windows 11 |
| Python | Python 3.10 or later |
| Node.js | Node.js 18 or later |
| npm | Included with Node.js |
| Memurai | Installed and running on port 6379 |
| Git | Required for GitHub operations |

Check your installations using PowerShell:

```powershell
python --version
node --version
npm --version
```

### Memurai Configuration

Memurai is used as the Redis-compatible service on Windows.

The application uses three Redis databases:

| Purpose | Redis Database | Connection |
|---|---:|---|
| Celery broker | 0 | redis://localhost:6379/0 |
| Celery results | 1 | redis://localhost:6379/1 |
| Application cache | 2 | redis://localhost:6379/2 |

Make sure Memurai is installed and its Windows service is running before starting the application.

---

## 5. One-Time Setup

The following setup is required only the first time.

### Step 1: Open the project folder

Open PowerShell and navigate to your project directory.

```powershell
cd "C:\Users\username\Downloads\milestone-10-final-no-emoji-icons"
```

Replace the path if your project is stored somewhere else.

### Step 2: Create the Python virtual environment

```powershell
cd .\backend

python -m venv venv
```

### Step 3: Activate the virtual environment

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks the activation script, run:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Then activate the environment again:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install backend dependencies

```powershell
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### Step 5: Install frontend dependencies

Open another PowerShell window.

```powershell
cd "C:\Users\username\Downloads\milestone-10-final-no-emoji-icons\frontend"

npm install
```

The one-time setup is now complete.

---

## 6. Mail Server Configuration

The application uses an external SMTP service such as Gmail to send emails.

You do not need to install or run a separate mail server on Windows.

### Gmail App Password Setup

1. Open your Google Account.
2. Enable 2-Step Verification.
3. Open [Google App Passwords](https://myaccount.google.com/apppasswords).
4. Create an App Password for your application.
5. Copy the generated 16-character password.

Use the App Password instead of your normal Gmail password.

App Password availability depends on your Google Account's security configuration.

### Create the mail settings file

Inside the `backend` folder, create:

```text
mail_settings.ps1
```

Add the following configuration, replacing the example values with your own:

```powershell
$env:MAIL_SERVER   = "smtp.gmail.com"
$env:MAIL_PORT     = "587"
$env:MAIL_USERNAME = "your-gmail-address@gmail.com"
$env:MAIL_PASSWORD = "your-16-character-app-password"
$env:MAIL_FROM     = "your-gmail-address@gmail.com"
$env:ADMIN_EMAIL   = "your-gmail-address@gmail.com"
```

Save the file.

**Important:** Never upload this file to GitHub or share your App Password.

### Load the mail settings

Whenever you open a new PowerShell window for Flask, Celery Worker or Celery Beat, activate the virtual environment and load the settings:

```powershell
. .\mail_settings.ps1
```

The dot followed by a space is important.

Environment variables are specific to each PowerShell window. Therefore, load the mail settings separately in every relevant terminal.

### Email recipients

- Daily reminders are sent to eligible trekkers using their registered email addresses.
- Monthly activity reports are sent to the address configured in `ADMIN_EMAIL`.

Changing `ADMIN_EMAIL` does not necessarily change the login email of an Admin account that already exists in the database.

### Test the email configuration

From the backend folder:

```powershell
cd "C:\Users\username\Downloads\milestone-10-final-no-emoji-icons\backend"

.\venv\Scripts\Activate.ps1

. .\mail_settings.ps1

python send_test_email.py your-receiving-email@gmail.com
```

A successful test should display a success message.

Check both Inbox and Spam/Junk.

The test email is only for checking SMTP connectivity and authentication. It is not the actual daily reminder or monthly report.

### Common email errors

| Error | Possible reason |
|---|---|
| Mail login failed | Incorrect Gmail App Password or 2-Step Verification issue |
| Connection unexpectedly closed | SMTP connection or authentication problem |
| Connection refused | SMTP server or network connection issue |
| Email is not configured | Mail settings were not loaded in that PowerShell window |

---

## 7. Running the Project on Windows

You need five PowerShell windows for the complete application setup.

### Window 1 - Memurai (Redis)

Memurai normally runs as a Windows service.

Check its status:

```powershell
Get-Service -Name Memurai
```

If the service is stopped:

```powershell
Start-Service -Name Memurai
```

Check the Redis connection:

```powershell
memurai-cli ping
```

Expected output:

```text
PONG
```

Check the port:

```powershell
Test-NetConnection localhost -Port 6379
```

Expected:

```text
TcpTestSucceeded : True
```

Memurai runs as a Windows service, so you do not need to keep this PowerShell window open.

### Window 2 - Flask Backend

Open a new PowerShell window.

```powershell
cd "C:\Users\username\Downloads\milestone-10-final-no-emoji-icons\backend"

.\venv\Scripts\Activate.ps1

. .\mail_settings.ps1

python app.py
```

Backend URL:

http://127.0.0.1:5000

Keep this window open.

### Window 3 - Vue Frontend

Open another PowerShell window.

```powershell
cd "C:\Users\username\Downloads\milestone-10-final-no-emoji-icons\frontend"

npm run dev
```

Frontend URL:

http://localhost:5173

Open this address in Chrome or Edge.

Keep this window open.

If frontend dependencies are missing, run `npm install` before `npm run dev`.

### Window 4 - Celery Worker

Open another PowerShell window.

```powershell
cd "C:\Users\username\Downloads\milestone-10-final-no-emoji-icons\backend"

.\venv\Scripts\Activate.ps1

. .\mail_settings.ps1

celery -A celery_app.celery worker --loglevel=info --pool=solo
```

The `--pool=solo` option is used for running the Celery worker in this native Windows setup.

The worker processes background tasks, including:

- Daily reminder emails.
- Monthly report emails.
- CSV export requests.

Keep this window open.

### Window 5 - Celery Beat

Open another PowerShell window.

```powershell
cd "C:\Users\username\Downloads\milestone-10-final-no-emoji-icons\backend"

.\venv\Scripts\Activate.ps1

. .\mail_settings.ps1

celery -A celery_app.celery beat --loglevel=info
```

Celery Beat schedules background jobs automatically.

Keep this window open.

Run only one Beat instance for this project.

### Recommended startup order

1. Memurai
2. Flask backend
3. Vue frontend
4. Celery Worker
5. Celery Beat

Make sure the mail settings are loaded before starting Flask, Celery Worker and Celery Beat.

---

## 8. Default Login and Demo Flow

### Default Login Credentials

| Role | Email | Password |
|---|---|---|
| Admin | admin@tma.com (or the email configured for your existing Admin account) | admin123 |
| Trek Staff | Created by Admin | Set by Admin |
| Trekker | Self-registration | Chosen during registration |

If the Admin login does not work, check the Admin account created in your database and the Admin setup logic.

Changing the `ADMIN_EMAIL` mail setting does not necessarily update an existing Admin account.

### Suggested Demonstration Flow

1. Log in as Admin.
2. Create a Trek Staff account.
3. Open the Treks section.
4. Create a trek with a future start date.
5. Assign the Trek Staff member to the trek.
6. Set the trek status to Open and configure available slots.
7. Log out from Admin.
8. Register a new Trekker account.
9. Log in as the Trekker.
10. Open Browse Treks.
11. Book the newly created trek.
12. Try booking the same trek again to verify duplicate-booking prevention.
13. Try booking a full or closed trek to verify booking restrictions.
14. Log in as the assigned Trek Staff member.
15. Open My Treks and manage the assigned trek.
16. Update trek status and participant information.
17. Log in again as the Trekker.
18. Open History and test the CSV export functionality.

---

## 9. Background Jobs

The application uses Celery and Celery Beat for background processing.

| Job | Schedule | Description |
|---|---|---|
| Daily reminders | Every day at 08:00 by default | Sends reminders to trekkers with booked treks starting within the next 7 days |
| Monthly activity report | First day of every month at 07:00 | Generates an HTML report and emails it to the Admin |
| CSV export | On demand | Generates the user's trekking history as a CSV file |

The daily reminder time can be configured using:

```text
REMINDER_HOUR
REMINDER_MINUTE
```

The defaults in the project configuration are:

```text
REMINDER_HOUR = 8
REMINDER_MINUTE = 0
```

### Run Daily Reminders Immediately

You do not have to wait until 8:00 AM to test the reminder job.

Make sure Memurai and the Celery Worker are running.

Open another PowerShell window:

```powershell
cd "C:\Users\username\Downloads\milestone-10-final-no-emoji-icons\backend"

.\venv\Scripts\Activate.ps1

. .\mail_settings.ps1

python run_jobs_now.py reminders
```

### Run Monthly Report Immediately

Use:

```powershell
python run_jobs_now.py report
```

The Celery Worker must be running to process these jobs.

### Important: Reminder Eligibility

The reminder task sends emails only when it finds eligible bookings for treks starting within the next seven days.

For example:

- If a user has booked a trek starting within the next seven days, the user may receive a reminder.
- If there are no eligible bookings, the task may return:

```text
Reminders sent: 0 (no booked trek starts in the next 7 days)
```

This means the task executed but did not find an eligible booking. It does not mean Celery failed.

### Check the Worker Window

When you trigger a job, check the Celery Worker terminal.

A successful task may show:

```text
Task ... succeeded
```

If an email fails, inspect the error shown in the worker terminal.

### Check Generated Files

If the application generates local report or email files, inspect the output folder:

```powershell
Get-ChildItem .\outbox
```

A generated local file does not by itself prove that an email was delivered. Check the task result and the recipient's email Inbox/Spam folder.

**Avoid repeatedly triggering the same job during testing**, because eligible records may cause duplicate emails.

### Check Application Setup

From the backend folder:

```powershell
python check_setup.py
```

This checks the configured Redis, cache and Celery setup.

---

## 10. Redis Cache

The application uses Redis databases for different purposes.

| Redis Database | Purpose |
|---|---|
| DB 0 | Celery message broker |
| DB 1 | Celery task results |
| DB 2 | Application cache |

The trek listing cache uses:

```text
treks:visible
```

The cache expiry is 60 seconds.

### Inspect the Cache

Open PowerShell and run:

```powershell
memurai-cli -n 2 KEYS "*"
```

Check the remaining expiry:

```powershell
memurai-cli -n 2 TTL treks:visible
```

View the cached data:

```powershell
memurai-cli -n 2 GET treks:visible
```

The cache is populated when the application requests the relevant trek listing.

### Verify Cache in the Browser

1. Open the application.
2. Log in as a Trekker.
3. Open Browse Treks.
4. Press F12 to open Developer Tools.
5. Select the Network tab.
6. Open the trek API request.
7. Inspect the response headers.

If the backend provides the `X-Cache` header:

- `HIT` indicates a cache hit.
- `MISS` indicates that the response was not served from the cache.

---

## 11. Stopping the Project

To stop the application, use `Ctrl + C` in the relevant PowerShell windows.

| Process | How to Stop |
|---|---|
| Flask Backend | Ctrl + C |
| Vue Frontend | Ctrl + C |
| Celery Worker | Ctrl + C |
| Celery Beat | Ctrl + C |
| Memurai | Normally leave the Windows service running |

If you want to stop Memurai manually, open Administrator PowerShell:

```powershell
Stop-Service -Name Memurai
```

---

## 12. Troubleshooting

| Problem | Solution |
|---|---|
| Frontend shows a network error | Make sure Flask is running on port 5000. |
| Memurai does not return PONG | Check the Memurai Windows service and start it if stopped. |
| Redis port connection fails | Check whether Memurai is listening on port 6379. |
| PowerShell blocks Activate.ps1 | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. |
| Celery command is not recognized | Activate the backend virtual environment and install the requirements. |
| Celery job says worker is not running | Start the Celery Worker and keep its terminal open. |
| Reminder task reports zero reminders | Check whether a user has booked a trek starting within the next seven days. |
| Email connection unexpectedly closes | Check the Gmail App Password, SMTP settings and internet connection. |
| Gmail authentication fails | Use a valid 16-character Google App Password, not your normal Gmail password. |
| Test email works but reminders do not | Check reminder eligibility and the Celery Worker logs. |
| CSV export does not complete | Make sure Memurai and the Celery Worker are running. |
| Port 5000 is already in use | Stop the previous Flask process using that port. |
| Port 5173 is already in use | Stop the previous Vite development server. |
| Admin login fails | Check the existing Admin account and backend Admin creation logic. |

### Resetting the Local Database

**Warning:** Resetting the database deletes local application data, including users, treks and bookings.

1. Stop the Flask backend.
2. Back up the existing database.
3. Identify the actual database file configured in `config.py`.
4. Delete the database only if you intend to reset all local application data.
5. Restart Flask if its startup logic is configured to create the database and initial data.

For example, if the configured database file is `tma.db` in the backend folder:

```powershell
Remove-Item .\tma.db
```

Do not run this command unless you intentionally want to remove the database.

---

## 13. Git and Secret Files

The project root `.gitignore` should exclude local credentials, virtual environments, generated files, databases and frontend dependencies.

Important entries include:

```gitignore
# Environment variables and secrets
.env
.env.*
!.env.example
backend/mail_settings.ps1
**/mail_settings.ps1

# Python
__pycache__/
*.py[cod]
venv/
.venv/

# Local databases
*.db
*.sqlite
*.sqlite3

# Generated output
backend/outbox/
outbox/

# Celery
celerybeat-schedule
celerybeat-schedule.*
celerybeat.pid

# Frontend
node_modules/
dist/
.vite/

# Logs
*.log

# Editors and operating systems
.vscode/
.idea/
.DS_Store
Thumbs.db
Desktop.ini
```

### Verify that Mail Settings Are Ignored

Run this command from the project root:

```powershell
git check-ignore backend/mail_settings.ps1
```

The command should return the matching ignored path.

**Important:** Adding a file to `.gitignore` does not remove it if it was already committed to Git. If a password or secret was committed previously, remove it from Git tracking and rotate the exposed credential.

Never commit:

- Gmail App Passwords.
- API keys.
- Private credentials.
- Local databases containing real user data.
- Virtual environments.
- Generated runtime files.

---

## Conclusion

The Trekking Management Application can be run locally on Windows using:

- Flask for the backend.
- Vue 3 and Vite for the frontend.
- SQLite for database storage.
- Memurai for Redis functionality.
- Celery and Celery Beat for background jobs.
- Gmail SMTP for email notifications.

The application supports Admin, Trek Staff and Trekker roles, trekking management, booking workflows, reminders, monthly reports, CSV exports and Redis caching.

**All development and local execution steps in this README use Windows PowerShell.**
