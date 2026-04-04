# Opencode Prompt Template

Use this template when asking opencode to update this project from another machine.

---

## Project Overview

- **Project Name**: EC2 & RDS Manager
- **Type**: Flask web application
- **Purpose**: Manage AWS EC2 and RDS instances with authentication and logging

---

## Quick Start

1. **Install dependencies**:
   ```bash
   cd app
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Run locally**:
   ```bash
   python run.py
   ```
   Access at: http://localhost:5000

3. **Run with Docker**:
   ```bash
   cd app
   docker compose up -d --build
   ```
   Access at: http://localhost:5001

---

## Key File Locations

| Component | Path |
|-----------|------|
| Main app | `app/app.py` |
| Entry point | `app/run.py` |
| AWS config | `app/core/config.py` (lines 12-14 - AWS credentials) |
| Database | `app/instance/app.db` (SQLite) |
| Routes | `app/views/` |
| Models | `app/models/__init__.py` |
| Templates | `app/templates/` |

---

## Your Request

Replace the section below with your specific request:

---

### What to change/fix/add?

[Describe your goal clearly. Example: "Add automatic log cleanup to delete logs older than 30 days"]

---

### Current issues (if any)

[Describe any bugs, errors, or unexpected behavior you're seeing]

---

### Important notes

- [ ] AWS credentials need to be set in `app/core/config.py` or environment variables
- [ ] Using SQLite database (not MySQL) - uses `?` placeholders, not `%s`
- [ ] Default login: `admin` / `admin123`
- [ ] Database is in `app/instance/app.db`

---

### What not to change

[List any files or features that should NOT be modified]

---

## Verification

After changes:
1. Run the app and test the feature
2. Check for any lint/typecheck errors if applicable
3. Verify database works correctly

---

## Example Prompts

### Example 1: Add feature
```
I want to add automatic log cleanup to delete logs older than 30 days.
The log_action function is in app/core/auth.py at line 198.
The logs table has created_at timestamp.
Please add a cleanup function that runs automatically.
```

### Example 2: Fix bug
```
The POST to /ec2/add returns 405 Method Not Allowed.
The route exists in app/views/ec2.py line 29.
Please fix this issue.
```

### Example 3: Add new permission
```
I want to add a new permission can_reboot_ec2 for rebooting instances.
This should appear in the user management page with a checkbox.
Update the database, models, views, and templates accordingly.
```
