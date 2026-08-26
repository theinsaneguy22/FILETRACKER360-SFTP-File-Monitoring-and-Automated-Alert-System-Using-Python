# FILETRACKER360 - SFTP-File-Monitoring-and-Automated-Alert-System-Using-Python
SFTP-File-Monitoring-and-Automated-Alert-System-Using-Python  A Python-based automation project designed to monitor business files received on Linux/SFTP servers and automatically identify missing, delayed, or incorrectly dated files.
The solution replaces repetitive manual monitoring with automated SFTP scanning, SLA-based file validation, email reporting, WhatsApp alerts, and End-of-Day summaries, improving operational visibility and reliability.

# Technologies Used
- Python
- Paramiko (SSH & SFTP)
- Linux Server
- SMTP & IMAP
- WhatsApp Green API
- Pillow (PIL)
- HTML Email Reports

# Project Workflow

Linux/SFTP Server → Secure SSH Connection → File Scanning → File & Date Validation → SLA/Time Check → Status Generation → Email Report → WhatsApp Image Alert → EOD Summary

# Project Features
## 1. Secure SFTP Monitoring
- Connects to the Linux server using SSH/SFTP.
- Automatically scans the configured SFTP directory.
- Eliminates repetitive manual server checking.

## 2. Automated File Validation
The system:
- Monitors multiple required files.
- Checks individual expected delivery times.
- Supports today's and yesterday's date requirements.
- Validates different filename/date formats.

## 3. Intelligent Status Detection
Automatically identifies:
🟢 FILE RECEIVED
🔴 MISSING / NOT RECEIVED
🟡 DATE MISMATCH / ERROR
🔵 LATE / INCREMENTAL FILE

## 4. Automated Email Reporting
- Generates dynamic HTML reports.
- Displays file name, status, arrival time, date and size.
- Uses visual status highlighting for quick identification.
- Sends automated hourly alerts.
- Generates End-of-Day reports.

## 5. WhatsApp Monitoring Alerts
- Generates visual monitoring reports as images.
- Sends file status reports through WhatsApp.
- Provides summary information along with the report.
- Helps the team identify critical issues quickly.

## 6. SLA-Based Monitoring
- Each file can have its own:
- Expected delivery time
- Monitoring window
- Date requirement
- File prefix

This allows multiple business files to be monitored automatically from a single system.

# Key Functionalities
- Automated Linux/SFTP connection
- Multi-file monitoring
- SLA-based file tracking
- Date validation
- Missing & delayed file detection
- Automated email alerts
- WhatsApp image reporting
- Hourly monitoring
- End-of-Day summary
- Automated status classification

# Business Impact
## Before Automation
- Manual server login
- Manual file checking
- Manual date verification
- Manual tracking of delayed files
- Manual status communication
- Manual daily reporting

## After Automation
- Single automated monitoring process
- Automatic file and date validation
- Immediate visibility of missing/delayed files
- Automated email & WhatsApp reporting
- Standardized monitoring process
- Reduced manual effort and errors

# Results
- Reduced repetitive manual monitoring
- Improved visibility of file delivery status
- Faster identification of missing and delayed files
- Reduced dependency on manual reporting
- Improved operational consistency
- Standardized daily file monitoring

# Author
- Bhushan Sachin Bhurke
- Role: Information Technology Executive
- Project: FILETRACKER360 - Python-Based SFTP File Monitoring & Automated Alert System
