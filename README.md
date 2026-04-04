# EC2/RDS Control Panel

A Flask web application for managing AWS EC2 instances and RDS databases with user authentication and activity logging.

## Features

- **EC2 Management**: Start, stop, add, remove, and auto-discover EC2 instances
- **RDS Management**: Start, stop, add, remove, and auto-discover RDS instances
- **User Authentication**: Secure login/register with role-based permissions
- **Activity Logs**: Track all user actions with timestamps
- **Profile Settings**: Change password, upload profile picture
- **Custom Branding**: Upload custom logo (displayed globally)
- **Dashboard**: Overview of all EC2 and RDS instances with real-time status
- **AWS Credentials Management**: Admin can set AWS credentials via UI (Settings page)
- **Auto-Discover**: One-click discovery of all EC2/RDS instances from your AWS account

## Requirements

- Python 3.10+
- AWS Account with EC2 and RDS instances
- AWS Access Key ID and Secret Access Key
- Docker & Docker Compose (optional)

## Local Development Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd web_utility_ec2_rds_turn_on/app
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
DB_PATH=instance/app.db
SECRET_KEY=your-secret-key-here
AWS_DEFAULT_REGION=us-east-1
```

> **Note:** AWS credentials can be configured in two ways:
> - Set in `.env` file: `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
> - **Or** set via the web UI: Login as admin and go to `/settings` to enter AWS credentials

### 5. Run the Application

```bash
python3 run.py
```

The application will be available at: `http://localhost:5000`

## Docker Deployment

### Build and Run

```bash
cd app
docker-compose up --build
```

### Configuration

Edit `docker-compose.yml` to set your environment variables:

```yaml
environment:
  - SECRET_KEY=your-secret-key-change-in-production
  - AWS_DEFAULT_REGION=us-east-1
  - DB_PATH=/app/instance/app.db
```

> **Note:** AWS credentials (`AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`) can also be set in docker-compose.yml, or configured via the web UI after login as admin.

### Stop the Application

```bash
docker-compose down
```

## AWS IAM Permissions

The AWS credentials must have the following permissions:

### EC2 Permissions
```json
{
  "Effect": "Allow",
  "Action": [
    "ec2:DescribeInstances",
    "ec2:StartInstances",
    "ec2:StopInstances"
  ],
  "Resource": "*"
}
```

### RDS Permissions
```json
{
  "Effect": "Allow",
  "Action": [
    "rds:DescribeDBInstances",
    "rds:StartDBInstance",
    "rds:StopDBInstance"
  ],
  "Resource": "*"
}
```

## Initial Setup (First Time)

After installing dependencies and configuring environment variables, run the setup script to create the database and admin user:

```bash
python3 setup.py --admin <username> <password>
```

Example:
```bash
python3 setup.py --admin admin password123
```

This will:
1. Create the database with all required tables
2. Create an admin user with full permissions
3. Update your `.env` file with the database path

Then start the application:
```bash
python3 run.py
```

Access the application at: `http://localhost:5000`

---

## User Management

### Create Admin User
```bash
python3 setup.py --admin <username> <password>
```

### Reset User Password

**Important:** You must specify your database path. Check your `.env` file for `DB_PATH`.

**Option 1: Using setup.py (Recommended)**
```bash
python3 setup.py --db-path /path/to/database.db --reset-password <username> <new_password>
```

**Option 2: Using reset_password.py**
```bash
DB_PATH=/path/to/database.db python3 reset_password.py <username> <new_password>
```

To create a new admin user if it doesn't exist:
```bash
DB_PATH=/path/to/database.db python3 reset_password.py <username> <new_password> --create
```

**Examples:**
```bash
# Reset password (default DB_PATH from .env is used if not specified)
python3 setup.py --reset-password admin newpassword123

# If using custom DB path, specify it explicitly
python3 setup.py --db-path /tmp/my-app.db --reset-password admin newpassword123

# Or set DB_PATH environment variable
DB_PATH=/tmp/my-app.db python3 reset_password.py admin newpassword123

# Create new admin user if none exists
python3 reset_password.py admin password123 --create
```

> **Forgot Password?** If you lost access to your account, use the scripts above to reset your password from the command line.

### Custom Database Path
```bash
python3 setup.py --db-path /path/to/database.db --admin admin secret123
```

### Setup Script Options
- `--admin USERNAME PASSWORD` : Create admin user
- `--reset-password USERNAME PASSWORD` : Reset existing user password
- `--db-path PATH` : Specify database location (must match DB_PATH in your .env file)
- `--skip-env` : Skip updating .env file

## Project Structure

```
app/
├── core/           # Core functionality
│   ├── config.py   # Configuration
│   ├── database.py # Database manager
│   ├── aws_client.py # AWS API wrapper
│   └── auth.py     # Authentication manager
├── models/         # Data models
├── views/          # Route handlers
├── templates/      # HTML templates
├── static/         # CSS, JS, uploads
├── instance/       # SQLite database storage
├── setup.py        # Initial setup and user management
├── reset_password.py # Legacy password reset script
├── run.py          # Application entry point
├── Dockerfile
└── docker-compose.yml
```

## Troubleshooting

### "Module not found" errors
Make sure you're running from the `app` directory and have activated the virtual environment.

### AWS credentials not working
- Verify your IAM user has the required permissions
- Check that the Access Key ID and Secret Access Key are correct
- Ensure the region matches your EC2/RDS instances

### Database errors
- If you see "attempt to write a readonly database", run the setup script with a writable path:
  ```bash
  python3 setup.py --db-path /tmp/web-utility.db --admin admin password123
  ```
- Then update your `.env` file: `DB_PATH=/tmp/web-utility.db`

### Cannot login after setup
1. Make sure the database path in `.env` matches where you created the database
2. Use the setup script to reset your password:
   ```bash
   python3 setup.py --reset-password admin newpassword
   ```

## License

MIT License
