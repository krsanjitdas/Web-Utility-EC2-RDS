# EC2 & RDS Manager - Setup Guide

A Flask-based web utility for managing AWS EC2 and RDS instances with user authentication, role-based access control, and activity logging.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [AWS Credentials Setup](#aws-credentials-setup)
3. [Project Structure](#project-structure)
4. [Running with Docker](#running-with-docker)
5. [First Time Setup](#first-time-setup)
6. [Configuration Options](#configuration-options)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

- Docker installed on target system
- AWS IAM user with appropriate permissions
- Web browser to access the application

---

## AWS Credentials Setup

### Step 1: Create IAM User

1. Go to AWS Console → IAM → Users
2. Click "Add users"
3. Create a new user (e.g., `ec2-rds-manager`)
4. Select "Access key - Programmatic access"

### Step 2: Attach Permissions

Create a custom policy with these permissions:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "ec2:DescribeInstances",
                "ec2:DescribeInstanceStatus",
                "ec2:StartInstances",
                "ec2:StopInstances",
                "rds:DescribeDBInstances",
                "rds:DescribeDBInstanceStatuses",
                "rds:StartDBInstance",
                "rds:StopDBInstance"
            ],
            "Resource": "*"
        }
    ]
}
```

### Step 3: Get Credentials

1. After creating the user, download the CSV or copy:
   - **Access Key ID**: e.g., `AKIAIOSFODNN7EXAMPLE`
   - **Secret Access Key**: e.g., `wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY`

---

## Project Structure

```
stage-ec2-on/
└── app/
    ├── Dockerfile           # Docker image definition
    ├── docker-compose.yml   # Docker Compose configuration
    ├── requirements.txt     # Python dependencies
    ├── run.py              # Application entry point
    ├── core/
    │   ├── config.py       # Configuration (AWS credentials here)
    │   ├── database.py    # SQLite database manager
    │   ├── auth.py        # Authentication & permissions
    │   └── aws_client.py  # AWS boto3 wrapper
    ├── models/             # Data models
    ├── views/              # Flask routes
    ├── templates/          # HTML templates
    └── instance/           # SQLite database (created on first run)
```

---

## Running with Docker

### Option 1: Using Docker Compose (Recommended)

**Step 1: Copy files to target system**

Transfer the entire `app/` folder to your target system.

**Step 2: Configure AWS credentials**

Edit `docker-compose.yml` and replace the placeholder values:

```yaml
environment:
  - SECRET_KEY=your-secret-key-change-in-production
  - AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE      # Replace with your Access Key
  - AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/...     # Replace with your Secret Key
  - AWS_DEFAULT_REGION=us-east-1                # Change if needed
```

**Step 3: Build and run**

```bash
cd /path/to/app
docker-compose up -d --build
```

**Step 4: Verify container is running**

```bash
docker-compose ps
```

**Step 5: Access the application**

Open your browser and navigate to:
```
http://localhost:5000
```

---

### Option 2: Using Docker Directly

**Step 1: Build the image**

```bash
cd /path/to/app
docker build -t ec2-rds-manager .
```

**Step 2: Run the container**

```bash
docker run -d \
  --name ec2-rds-manager \
  -p 5000:5000 \
  -e AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE \
  -e AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/... \
  -e AWS_DEFAULT_REGION=us-east-1 \
  -e SECRET_KEY=your-secret-key \
  -v $(pwd)/instance:/app/instance \
  -v $(pwd)/static/uploads:/app/static/uploads \
  ec2-rds-manager
```

---

## First Time Setup

### Default Credentials

After first run, the application creates a default admin user:

| Field | Value |
|-------|-------|
| Username | `admin` |
| Password | `admin123` |

### Important: Change Default Password

1. Login with `admin` / `admin123`
2. Go to **Profile** in the navigation
3. Change your password immediately

### Adding EC2/RDS Instances

**To add an EC2 instance:**

1. Click **EC2** in the navigation
2. Click **Add EC2 Instance** button
3. Enter:
   - **Instance ID**: e.g., `i-0abc123def456789a`
   - **Name**: e.g., `Production Server`
   - **Region**: e.g., `us-east-1`
4. Click **Add**

**To add an RDS instance:**

1. Click **RDS** in the navigation
2. Click **Add RDS Instance** button
3. Enter:
   - **Instance Identifier**: e.g., `production-db`
   - **Engine**: e.g., `mysql`, `postgres`, `oracle-se`, etc.
   - **Region**: e.g., `us-east-1`
4. Click **Add**

---

## Configuration Options

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key for sessions | `dev-secret-key-change-in-production` |
| `AWS_ACCESS_KEY_ID` | AWS IAM Access Key | (empty - must be set) |
| `AWS_SECRET_ACCESS_KEY` | AWS IAM Secret Key | (empty - must be set) |
| `AWS_DEFAULT_REGION` | Default AWS region | `us-east-1` |
| `DB_PATH` | Path to SQLite database | `instance/app.db` |

### Changing Configuration

**Option 1: Via docker-compose.yml**

```yaml
environment:
  - AWS_DEFAULT_REGION=eu-west-1
  - SECRET_KEY=my-new-secret-key
```

**Option 2: Via environment file**

Create a `.env` file:

```
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/...
AWS_DEFAULT_REGION=us-east-1
SECRET_KEY=my-secret-key
```

Then update docker-compose.yml:

```yaml
env_file:
  - .env
```

---

## Troubleshooting

### Container won't start

```bash
# Check container logs
docker-compose logs

# Common issues:
# - Port 5000 already in use → change port in docker-compose.yml
# - Missing AWS credentials → verify environment variables
```

### Cannot connect to AWS

1. Verify credentials are correct
2. Check IAM user has required permissions
3. Ensure region is correct
4. Check AWS credentials are not expired

### Database error

```bash
# Remove and recreate database
rm -rf instance/app.db
docker-compose restart
```

### Reset to default

```bash
# Stop container, remove database, rebuild
docker-compose down
rm -rf instance/app.db
docker-compose up -d --build
```

---

## Useful Docker Commands

```bash
# View logs
docker-compose logs -f

# Restart application
docker-compose restart

# Stop application
docker-compose down

# Rebuild after changes
docker-compose up -d --build

# Access container shell
docker-compose exec webapp sh
```

---

## Security Notes

1. **Never commit** AWS credentials to version control
2. **Use IAM roles** where possible instead of access keys
3. **Rotate credentials** regularly
4. **Use strong SECRET_KEY** in production
5. **Enable HTTPS** with reverse proxy (nginx) for production

---

## Support

For issues or questions, check:
- Application logs: `docker-compose logs`
- AWS CloudWatch logs for API errors
- IAM policy simulator for permission issues