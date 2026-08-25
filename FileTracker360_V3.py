import os
import sys
import smtplib
import imaplib
import paramiko
import requests
import urllib3
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from PIL import Image, ImageDraw, ImageFont

# ==========================================================
# 1. RUN CONFIGURATION & CREDENTIALS
# ==========================================================

# True  = Run from Windows/local laptop and connect to Linux via SSH
# False = Run directly on Linux server via Crontab
RUN_VIA_SSH = True

HOST = "Hostname"
PORT = "port"
USERNAME = "username"
PASSWORD = "password"

REMOTE_FOLDER = "path"

# Email Configuration
SMTP_SERVER = "smtp_server"
SMTP_PORT = "port"
IMAP_SERVER = "imap_server"
IMAP_PORT = "port"
EMAIL_USERNAME = "email_id"
EMAIL_PASSWORD = "password"
EMAIL_TO = ["abc@mail.com"]
EMAIL_CC = ["bce@mail.com" , "cde@mail.com"]

# Green API WhatsApp Configuration
GREEN_ID_INSTANCE = "ID"
GREEN_API_TOKEN = "TOKEN"

# WhatsApp individual number:
# Example: 919876543210@c.us
#
# WhatsApp Group:
# Example: 120363xxxxxxxxxxxx@g.us
GREEN_CHAT_ID = "CHAT_ID"

# Lookback for hourly monitoring
LOOKBACK_MINUTES = 60

# Indian Standard Time
IST = timezone(timedelta(hours=5, minutes=30))

# Temporary image folder
IMAGE_FOLDER = "/tmp/sftp_monitor_images"
os.makedirs(IMAGE_FOLDER, exist_ok=True)

# ==========================================================
# 2. REQUIRED FILES MAPPING & SLA SCHEDULES
# ==========================================================

FILES_CONFIG = [
    # YESTERDAY'S EXPECTED DATE FILES
    {
        "name": "Mobile Number Rejection MIS",
        "prefix": "Mobile_Number_Rejection_MIS",
        "date_mode": "yesterday",
        "date_format": "%Y%m%d",
        "expected_by": "06:10",
        "window_start": "06:00",
        "window_end": "07:00"
    },
    {
        "name": "Vendor MIS Data",
        "prefix": "Vendor_MIS_Data",
        "date_mode": "yesterday",
        "date_format": "%Y%m%d",
        "expected_by": "06:10",
        "window_start": "06:00",
        "window_end": "07:00"
    },
    {
        "name": "AA MIS",
        "prefix": "AA-MIS",
        "date_mode": "yesterday",
        "date_format": "%d-%b-%Y",
        "expected_by": "07:10",
        "window_start": "07:00",
        "window_end": "08:00"
    },

    # TODAY'S EXPECTED DATE FILES
    {
        "name": "CYOR report (S_3_0_LAP)",
        "prefix": "S_3_0_LAP",
        "date_mode": "today",
        "date_format": "%d_%b_%Y",
        "expected_by": "06:10",
        "window_start": "06:00",
        "window_end": "07:00"
    },
    {
        "name": "Timeline Data",
        "prefix": "TIMELINE_DATA",
        "date_mode": "today",
        "date_format": "%Y%m%d",
        "expected_by": "07:10",
        "window_start": "07:00",
        "window_end": "08:00"
    },
    {
        "name": "Credit Limit Data",
        "prefix": "CREDIT_LIMIT_DATA",
        "date_mode": "today",
        "date_format": "%Y%m%d",
        "expected_by": "08:10",
        "window_start": "08:00",
        "window_end": "09:00"
    },
    {
        "name": "Manual Banking MIS",
        "prefix": "MANUAL_BANKING_MIS",
        "date_mode": "today",
        "date_format": "%Y%m%d",
        "expected_by": "08:40",
        "window_start": "08:30",
        "window_end": "09:30"
    },
    {
        "name": "ICICI LOMBARD MIS",
        "prefix": "ICICI_LOMBARD_MIS_FLEXI_PROD",
        "date_mode": "today",
        "date_format": "%Y%m%d",
        "expected_by": "08:40",
        "window_start": "08:30",
        "window_end": "09:30"
    },
    {
        "name": "CARE INSURANCE MIS",
        "prefix": "CARE_INSURANCE_MIS_FLEXI_PROD",
        "date_mode": "today",
        "date_format": "%Y%m%d",
        "expected_by": "08:40",
        "window_start": "08:30",
        "window_end": "09:30"
    },
    {
        "name": "S PDD RECE",
        "prefix": "S_PDD_RECE",
        "date_mode": "today",
        "date_format": "%d_%b_%Y",
        "expected_by": "09:10",
        "window_start": "09:00",
        "window_end": "10:00"
    },
    {
        "name": "S PDD PEND",
        "prefix": "S_PDD_PEND",
        "date_mode": "today",
        "date_format": "%d_%b_%Y",
        "expected_by": "09:10",
        "window_start": "09:00",
        "window_end": "10:00"
    },
    {
        "name": "S PDD WAIV",
        "prefix": "S_PDD_WAIV",
        "date_mode": "today",
        "date_format": "%d_%b_%Y",
        "expected_by": "09:10",
        "window_start": "09:00",
        "window_end": "10:00"
    },
    {
        "name": "S DISBURSA",
        "prefix": "S_DISBURSA",
        "date_mode": "today",
        "date_format": "%d_%b_%Y",
        "expected_by": "09:10",
        "window_start": "09:00",
        "window_end": "10:00"
    },
    {
        "name": "S TAT MIS",
        "prefix": "S_TAT_MIS",
        "date_mode": "today",
        "date_format": "%d_%b_%Y",
        "expected_by": "09:10",
        "window_start": "09:00",
        "window_end": "10:00"
    },
    {
        "name": "ESIGN MIS",
        "prefix": "ESIGN_MIS",
        "date_mode": "today",
        "date_format": "%Y%m%d",
        "expected_by": "09:10",
        "window_start": "09:00",
        "window_end": "10:00"
    },
    {
        "name": "CIBIL HITS COUNT",
        "prefix": "CIBIL_HITS_COUNT",
        "date_mode": "today",
        "date_format": "%Y%m%d",
        "expected_by": "10:10",
        "window_start": "10:00",
        "window_end": "11:00"
    },
    {
        "name": "AADHAAR MIS",
        "prefix": "AADHAAR_MIS",
        "date_mode": "today",
        "date_format": "%Y%m%d",
        "expected_by": "10:10",
        "window_start": "10:00",
        "window_end": "11:00"
    },
]

# ==========================================================
# 3. HELPER FUNCTIONS
# ==========================================================

def format_file_size(size_bytes):
    if size_bytes == 0:
        return "0 MB"

    mb = size_bytes / (1024 * 1024)

    if mb < 0.01:
        kb = size_bytes / 1024
        return f"{kb:.2f} KB"

    return f"{mb:.2f} MB"


def create_ssh_client():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    ssh.connect(
        HOST,
        port=PORT,
        username=USERNAME,
        password=PASSWORD,
        timeout=30
    )

    return ssh


def fetch_server_files(ssh=None):
    if RUN_VIA_SSH:

        close_ssh = False

        if ssh is None:
            ssh = create_ssh_client()
            close_ssh = True

        sftp = ssh.open_sftp()

        try:
            remote_attrs = sftp.listdir_attr(REMOTE_FOLDER)

            files = [
                (f.filename, f.st_mtime, f.st_size)
                for f in remote_attrs
            ]

        finally:
            sftp.close()

            if close_ssh:
                ssh.close()

        return files

    else:

        files = []

        if os.path.exists(REMOTE_FOLDER):

            for filename in os.listdir(REMOTE_FOLDER):

                filepath = os.path.join(
                    REMOTE_FOLDER,
                    filename
                )

                if os.path.isfile(filepath):

                    files.append(
                        (
                            filename,
                            os.path.getmtime(filepath),
                            os.path.getsize(filepath)
                        )
                    )

        return files



def get_file_datetime(mtime_ts):
    return (
        datetime.fromtimestamp(
            mtime_ts,
            tz=timezone.utc
        ).astimezone(IST)
    )


def is_file_present_today(item, server_files, now):

    yesterday = now - timedelta(days=1)

    expected_date = (
        yesterday
        if item["date_mode"] == "yesterday"
        else now
    )

    expected_date_str = expected_date.strftime(
        item["date_format"]
    )

    start_of_day = now.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    for filename, mtime_ts, _ in server_files:

        file_mtime = get_file_datetime(mtime_ts)

        if (
            filename.lower().startswith(
                item["prefix"].lower()
            )
            and expected_date_str in filename
            and start_of_day <= file_mtime <= now
        ):
            return True

    return False


# ==========================================================
# 4. AUDIT LOGIC
# ==========================================================

def run_sla_window_check(server_files, now):

    delayed_files = []

    for item in FILES_CONFIG:

        exp_h, exp_m = map(
            int,
            item["expected_by"].split(":")
        )

        expected_dt = now.replace(
            hour=exp_h,
            minute=exp_m,
            second=0,
            microsecond=0
        )

        if now >= expected_dt:

            if not is_file_present_today(
                item,
                server_files,
                now
            ):

                delayed_files.append(
                    {
                        "name": item["name"],
                        "window": (
                            f"{item['window_start']} - "
                            f"{item['window_end']}"
                        ),
                        "expected_by": expected_dt.strftime(
                            "%I:%M %p"
                        )
                    }
                )

    return delayed_files


def run_hourly_audit(
    server_files,
    now,
    ssh_client=None
):

    window_start = (
        now - timedelta(
            minutes=LOOKBACK_MINUTES
        )
    )

    yesterday = now - timedelta(days=1)

    arrived_files = []

    for item in FILES_CONFIG:

        expected_date = (
            yesterday
            if item["date_mode"] == "yesterday"
            else now
        )

        expected_date_str = expected_date.strftime(
            item["date_format"]
        )

        for filename, mtime_ts, size_bytes in server_files:

            file_mtime = get_file_datetime(mtime_ts)

            if not (
                filename.lower().startswith(
                    item["prefix"].lower()
                )
                and window_start <= file_mtime <= now
            ):
                continue


            if expected_date_str in filename:

                w_end_h, w_end_m = map(
                    int,
                    item["window_end"].split(":")
                )

                window_end_dt = now.replace(
                    hour=w_end_h,
                    minute=w_end_m,
                    second=0,
                    microsecond=0
                )

                is_late = file_mtime > window_end_dt

                arrived_files.append(
                    {
                        "name": item["name"],
                        "time": file_mtime.strftime(
                            "%I:%M %p"
                        ),
                        "date": expected_date.strftime(
                            "%d-%b-%Y"
                        ),
                        "size": format_file_size(
                            size_bytes
                        ),
                        "filename": filename,
                        "status": (
                            "INCREMENTAL FILE RECEIVED"
                            if is_late
                            else "FILE RECEIVED"
                        )
                    }
                )

            else:

                if item["date_mode"] == "today":
                    err_msg = (
                        "ERROR: Yesterday Date "
                        "Received Today"
                    )
                else:
                    err_msg = (
                        "ERROR: Today Date "
                        "Received on Yesterday File"
                    )

                arrived_files.append(
                    {
                        "name": item["name"],
                        "time": file_mtime.strftime(
                            "%I:%M %p"
                        ),
                        "date": expected_date.strftime(
                            "%d-%b-%Y"
                        ),
                        "size": format_file_size(
                            size_bytes
                        ),
                        "filename": filename,
                        "status": f"ERROR: {err_msg}"
                    }
                )

    return arrived_files, window_start, now


def run_eod_summary_audit(
    server_files,
    now,
    ssh_client=None
):

    start_of_day = now.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    yesterday = now - timedelta(days=1)

    summary_report = []

    for item in FILES_CONFIG:

        expected_date = (
            yesterday
            if item["date_mode"] == "yesterday"
            else now
        )

        expected_date_str = expected_date.strftime(
            item["date_format"]
        )

        wrong_date = (
            now
            if item["date_mode"] == "yesterday"
            else yesterday
        )

        wrong_date_str = wrong_date.strftime(
            item["date_format"]
        )

        found_any = False

        # Sort newest first
        matching_files = sorted(
            server_files,
            key=lambda x: x[1],
            reverse=True
        )

        for filename, mtime_ts, size_bytes in matching_files:

            file_mtime = get_file_datetime(mtime_ts)

            if not (
                filename.lower().startswith(
                    item["prefix"].lower()
                )
                and start_of_day <= file_mtime <= now
            ):
                continue

            time_str = file_mtime.strftime(
                "%I:%M %p"
            )

            if expected_date_str in filename:

                summary_report.append(
                    {
                        "name": item["name"],
                        "status": "FILE RECEIVED",
                        "time": time_str,
                        "date": expected_date.strftime(
                            "%d-%b-%Y"
                        ),
                        "size": format_file_size(
                            size_bytes
                        ),
                        "filename": filename
                    }
                )

                found_any = True
                break

            elif wrong_date_str in filename:

                if item["date_mode"] == "yesterday":
                    err_msg = (
                        "ERROR: Today Date Sent "
                        "on Yesterday File"
                    )
                else:
                    err_msg = (
                        "ERROR: Yesterday File "
                        "Sent Today"
                    )

                summary_report.append(
                    {
                        "name": item["name"],
                        "status": err_msg,
                        "time": time_str,
                        "date": wrong_date.strftime(
                            "%d-%b-%Y"
                        ),
                        "size": format_file_size(
                            size_bytes
                        ),
                        "filename": filename
                    }
                )

                found_any = True
                break

        if not found_any:

            summary_report.append(
                {
                    "name": item["name"],
                    "status": "MISSING / NOT RECEIVED TODAY",
                    "time": "N/A",
                    "date": expected_date.strftime(
                        "%d-%b-%Y"
                    ),
                    "size": "0 MB",
                    "filename": "None"
                }
            )

    return summary_report, start_of_day, now


# ==========================================================
# 5. IMAGE REPORT GENERATOR
# ==========================================================

def load_font(size, bold=False):

    font_candidates = []

    if bold:
        font_candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
        ]
    else:
        font_candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
        ]

    # Windows fonts
    if os.name == "nt":
        if bold:
            font_candidates.extend(
                [
                    "C:/Windows/Fonts/arialbd.ttf",
                    "C:/Windows/Fonts/calibrib.ttf",
                ]
            )
        else:
            font_candidates.extend(
                [
                    "C:/Windows/Fonts/arial.ttf",
                    "C:/Windows/Fonts/calibri.ttf",
                ]
            )

    for font_path in font_candidates:
        if os.path.exists(font_path):
            return ImageFont.truetype(
                font_path,
                size
            )

    return ImageFont.load_default()


def create_summary_image(
    report,
    title,
    output_file
):

    WIDTH = 1600
    HEADER_HEIGHT = 180
    ROW_HEIGHT = 78
    FOOTER_HEIGHT = 130

    columns = [
        ("FILE NAME", 500),
        ("STATUS", 400),
        ("TIME", 300),
        ("DATE", 200),
        ("SIZE", 200),
    ]

    # ==========================================================
    # CORRECT IMAGE HEIGHT
    # ==========================================================

    height = (
        HEADER_HEIGHT
        + ROW_HEIGHT
        + (len(report) * ROW_HEIGHT)
        + FOOTER_HEIGHT
    )

    img = Image.new(
        "RGB",
        (WIDTH, height),
        "#FFFFFF"
    )

    draw = ImageDraw.Draw(img)

    font_title = load_font(34, bold=True)
    font_subtitle = load_font(21, bold=False)
    font_header = load_font(20, bold=True)
    font_row = load_font(18, bold=False)
    font_row_bold = load_font(18, bold=True)
    font_footer = load_font(22, bold=True)

    # ==========================================================
    # HEADER
    # ==========================================================

    draw.rectangle(
        [0, 0, WIDTH, HEADER_HEIGHT],
        fill="#1F4E78"
    )

    draw.text(
        (40, 30),
        title,
        fill="#FFFFFF",
        font=font_title
    )

    draw.text(
        (40, 95),
        "SFTP File Monitoring | TEAM SMG",
        fill="#FFFFFF",
        font=font_subtitle
    )

    draw.text(
        (40, 130),
        "Generated: "
        + datetime.now(IST).strftime(
            "%d-%b-%Y %I:%M %p"
        ),
        fill="#FFFFFF",
        font=font_subtitle
    )

    # ==========================================================
    # TABLE HEADER
    # ==========================================================

    table_header_y = HEADER_HEIGHT

    x = 0

    for col_name, col_width in columns:

        draw.rectangle(
            [
                x,
                table_header_y,
                x + col_width,
                table_header_y + ROW_HEIGHT
            ],
            fill="#D9EAF7",
            outline="#8FA8BA",
            width=2
        )

        draw.text(
            (
                x + 12,
                table_header_y + 25
            ),
            col_name,
            fill="#17365D",
            font=font_header
        )

        x += col_width

    # ==========================================================
    # COUNTERS
    # ==========================================================

    received = 0
    missing = 0
    errors = 0
    incremental = 0

    # ==========================================================
    # DATA ROWS
    # ==========================================================

    row_y = table_header_y + ROW_HEIGHT

    for row in report:

        status = str(
            row.get("status", "")
        )

        status_upper = status.upper()

        if "MISSING" in status_upper:

            missing += 1
            bg_color = "#FDE2E2"

        elif "ERROR" in status_upper:

            errors += 1
            bg_color = "#FFF2CC"

        elif "INCREMENTAL" in status_upper:

            incremental += 1
            received += 1
            bg_color = "#DDEBF7"

        else:

            received += 1
            bg_color = "#E2F0D9"

        values = [
            str(row.get("name", "")),
            status,
            str(row.get("time", "")),
            str(row.get("date", "")),
            str(row.get("size", ""))
        ]

        x = 0

        for index, ((_, col_width), value) in enumerate(
            zip(columns, values)
        ):

            draw.rectangle(
                [
                    x,
                    row_y,
                    x + col_width,
                    row_y + ROW_HEIGHT
                ],
                fill=bg_color,
                outline="#B7B7B7",
                width=1
            )

            display_value = value

            if index == 0 and len(display_value) > 32:

                display_value = (
                    display_value[:29] + "..."
                )

            if index == 1 and len(display_value) > 27:

                display_value = (
                    display_value[:24] + "..."
                )

            row_font = (
                font_row_bold
                if index in (0, 1)
                else font_row
            )

            draw.text(
                (
                    x + 12,
                    row_y + 24
                ),
                display_value,
                fill="#222222",
                font=row_font
            )

            x += col_width

        # Move to next row
        row_y += ROW_HEIGHT

    # ==========================================================
    # FOOTER
    # ==========================================================

    footer_y = row_y

    draw.rectangle(
        [
            0,
            footer_y,
            WIDTH,
            height
        ],
        fill="#F7F7F7"
    )

    total = len(report)

    summary = (
        f"TOTAL: {total}    |    "
        f"RECEIVED: {received}    |    "
        f"MISSING: {missing}    |    "
        f"ERROR: {errors}"
    )

    if incremental:

        summary += (
            f"    |    LATE/INCREMENTAL: "
            f"{incremental}"
        )

    draw.text(
        (40, footer_y + 20),
        summary,
        fill="#1F1F1F",
        font=font_footer
    )

    draw.text(
        (40, footer_y + 75),
        "TEAM SMG - Automated SFTP File Monitoring",
        fill="#666666",
        font=font_subtitle
    )

    # ==========================================================
    # SAVE IMAGE
    # ==========================================================

    img.save(
        output_file,
        "JPEG",
        quality=92,
        optimize=True
    )

    print(
        f"Summary image created: {output_file}"
    )

    return output_file


# ==========================================================
# 6. GREEN API WHATSAPP
# ==========================================================

def send_green_api_whatsapp(
    chat_id,
    text_message
):

    if not text_message:
        return

    url = (
        f"https://api.green-api.com/"
        f"waInstance{GREEN_ID_INSTANCE}/"
        f"sendMessage/{GREEN_API_TOKEN}"
    )

    payload = {
        "chatId": chat_id,
        "message": text_message
    }

    headers = {
        "Content-Type": "application/json"
    }

    try:

        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=30,
            verify=False
        )

        if response.status_code == 200:
            print(
                "WhatsApp text alert sent successfully."
            )
        else:
            print(
                "Green API Text Error:",
                response.status_code,
                response.text
            )

    except Exception as e:
        print(
            f"Green API text dispatch error: {e}"
        )


def send_green_api_image(
    chat_id,
    image_path,
    caption=""
):

    if not image_path:
        return

    if not os.path.exists(image_path):
        print(
            f"WhatsApp image not found: "
            f"{image_path}"
        )
        return

    url = (
        f"https://media.green-api.com/"
        f"waInstance{GREEN_ID_INSTANCE}/"
        f"sendFileByUpload/{GREEN_API_TOKEN}"
    )

    try:

        with open(image_path, "rb") as image_file:

            files = {
                "file": (
                    os.path.basename(image_path),
                    image_file,
                    "image/jpeg"
                )
            }

            data = {
                "chatId": chat_id,
                "caption": caption,
                "fileName": os.path.basename(
                    image_path
                )
            }

            response = requests.post(
                url,
                data=data,
                files=files,
                timeout=90,
                verify=False
            )

        if response.status_code == 200:

            print(
                "WhatsApp summary image "
                "sent successfully."
            )

        else:

            print(
                "Green API Image Error:",
                response.status_code,
                response.text
            )

    except Exception as e:

        print(
            f"Green API image dispatch error: {e}"
        )


# ==========================================================
# 7. EMAIL
# ==========================================================

def save_to_sent_folder(msg):

    try:

        imap = imaplib.IMAP4(
            IMAP_SERVER,
            IMAP_PORT
        )

        imap.starttls()

        imap.login(
            EMAIL_USERNAME,
            EMAIL_PASSWORD
        )

        imap.append(
            "Sent",
            "\\Seen",
            imaplib.Time2Internaldate(
                datetime.now().timestamp()
            ),
            msg.as_bytes()
        )

        imap.logout()

        print(
            "Successfully saved copy "
            "to IMAP Sent folder."
        )

    except Exception as e:

        print(
            f"IMAP Sync Warning: {e}"
        )


def send_email(
    subject,
    plain_text,
    html_body
):

    msg = EmailMessage()

    msg["From"] = EMAIL_USERNAME
    msg["To"] = ", ".join(EMAIL_TO)
    msg["Cc"] = ", ".join(EMAIL_CC)
    msg["Subject"] = subject

    msg.set_content(plain_text)

    msg.add_alternative(
        html_body,
        subtype="html"
    )

    try:

        recipients = EMAIL_TO + EMAIL_CC

        with smtplib.SMTP(
            SMTP_SERVER,
            SMTP_PORT,
            timeout=60
        ) as smtp:

            smtp.starttls()

            smtp.login(
                EMAIL_USERNAME,
                EMAIL_PASSWORD
            )

            smtp.send_message(
                msg,
                to_addrs=recipients
            )

        print(
            "Email sent via SMTP successfully."
        )

        save_to_sent_folder(msg)

    except Exception as e:

        print(
            f"Failed to send email: {e}"
        )


# ==========================================================
# 8. EMAIL HTML REPORT
# ==========================================================

def build_html_table(
    report,
    title,
    date_text
):

    html = f"""
    <html>
    <body style="
        font-family: Arial, sans-serif;
        font-size: 12pt;
        color: #333333;
    ">

    <p>Hi Team,</p>

    <p>
    Please find the
    <b>{title}</b>
    for <b>{date_text}</b>.
    </p>

    <table
        border="1"
        cellpadding="6"
        cellspacing="0"
        style="
            border-collapse: collapse;
            width: 100%;
            max-width: 1200px;
            font-family: Arial, sans-serif;
            font-size: 10pt;
        "
    >

    <thead>
    <tr style="
        background-color: #D9EAF7;
        font-weight: bold;
    ">
        <th>FILE NAME</th>
        <th>STATUS</th>
        <th>ARRIVAL TIME</th>
        <th>FILE DATE</th>
        <th>FILE SIZE</th>
    </tr>
    </thead>

    <tbody>
    """

    for r in report:

        status = str(
            r.get("status", "")
        )

        if "MISSING" in status.upper():
            bg = "#FDE2E2"

        elif "ERROR" in status.upper():
            bg = "#FFF2CC"

        else:
            bg = "#E2F0D9"

        html += f"""
        <tr style="background-color: {bg};">

            <td>
                <b>{r.get("name", "")}</b>
            </td>

            <td>
                {status}
            </td>

            <td>
                {r.get("time", "")}
            </td>

            <td>
                {r.get("date", "")}
            </td>

            <td>
                {r.get("size", "")}
            </td>


        </tr>
        """

    html += """
    </tbody>
    </table>

    <p>
        Thanks & Regards,<br>
        <b>TEAM SMG</b>
    </p>

    </body>
    </html>
    """

    return html


def build_plain_text(
    report,
    title,
    date_text
):

    text = (
        f"Hi Team,\n\n"
        f"{title} for {date_text}.\n\n"
    )

    for r in report:

        text += (
            f"- {r.get('name', '')} | "
            f"Status: {r.get('status', '')} | "
            f"Time: {r.get('time', '')} | "
            f"Date: {r.get('date', '')} | "
            f"Size: {r.get('size', '')} | "
        )

    text += (
        "\nThanks & Regards,\n"
        "TEAM SMG"
    )

    return text


# ==========================================================
# 9. IMAGE CAPTION
# ==========================================================

def create_whatsapp_caption(
    report,
    title
):

    total = len(report)

    received = 0
    missing = 0
    errors = 0

    for row in report:

        status = str(
            row.get("status", "")
        ).upper()

        if "MISSING" in status:
            missing += 1

        elif "ERROR" in status:
            errors += 1

        else:
            received += 1

    return (
        f"📊 *{title}*\n\n"
        f"📁 Total Files: {total}\n"
        f"✅ Received: {received}\n"
        f"❌ Missing: {missing}\n"
        f"⚠️ Errors: {errors}\n\n"
        f"Please refer to the attached image "
        f"for the complete file-wise summary.\n\n"
        f"Thanks & Regards,\n"
        f"*TEAM SMG*"
    )


# ==========================================================
# 10. MAIN EXECUTION
# ==========================================================

if __name__ == "__main__":

    now = datetime.now(IST)

    ssh_client = (
        create_ssh_client()
        if RUN_VIA_SSH
        else None
    )

    try:

        print(
            "=" * 70
        )

        print(
            "SFTP FILE MONITORING STARTED"
        )

        print(
            "Current IST:",
            now.strftime(
                "%d-%b-%Y %I:%M:%S %p"
            )
        )

        print(
            "=" * 70
        )

        server_files = fetch_server_files(
            ssh=ssh_client
        )

        print(
            f"Files found on server: "
            f"{len(server_files)}"
        )

        # --------------------------------------------------
        # Execution Mode
        #
        # python script.py hourly
        # python script.py fullday
        #
        # If no argument:
        # 11:25 PM onward = EOD
        # otherwise hourly
        # --------------------------------------------------

        mode = (
            sys.argv[1].lower()
            if len(sys.argv) > 1
            else (
                "fullday"
                if (
                    now.hour == 23
                    and now.minute >= 25
                )
                else "hourly"
            )
        )

        # ==================================================
        # EOD MODE
        # ==================================================

        if mode == "fullday":

            print(
                "Running EOD Summary Audit..."
            )

            eod_report, start_time, end_time = (
                run_eod_summary_audit(
                    server_files,
                    now,
                    ssh_client=ssh_client
                )
            )

            date_str = now.strftime(
                "%d-%b-%Y"
            )

            subject = (
                "END OF DAY SUMMARY REPORT - "
                f"Server File Monitoring "
                f"[{date_str}]"
            )

            plain_text = build_plain_text(
                eod_report,
                "End-of-Day File Arrival Summary",
                date_str
            )

            html_body = build_html_table(
                eod_report,
                "End-of-Day File Arrival Summary",
                date_str
            )

            # Email
            send_email(
                subject,
                plain_text,
                html_body
            )

            # WhatsApp Image
            image_file = os.path.join(
                IMAGE_FOLDER,
                f"sftp_eod_"
                f"{now.strftime('%Y%m%d')}.jpg"
            )

            create_summary_image(
                eod_report,
                f"EOD FILE MONITORING SUMMARY - {date_str}",
                image_file
            )

            caption = create_whatsapp_caption(
                eod_report,
                "EOD FILE MONITORING SUMMARY"
            )

            send_green_api_image(
                GREEN_CHAT_ID,
                image_file,
                caption
            )

            try:
                os.remove(image_file)
            except Exception:
                pass

        # ==================================================
        # HOURLY MODE
        # ==================================================

        else:

            print(
                "Running Hourly File Audit..."
            )

            # ------------------------------------------------
            # SLA Missing Check
            # ------------------------------------------------

            delayed_files = (
                run_sla_window_check(
                    server_files,
                    now
                )
            )

            # ------------------------------------------------
            # Arrival Check
            # ------------------------------------------------

            arrived_files, window_start, window_end = (
                run_hourly_audit(
                    server_files,
                    now,
                    ssh_client=ssh_client
                )
            )

            time_label = (
                f"{window_start.strftime('%I:%M %p')} "
                f"to "
                f"{window_end.strftime('%I:%M %p')}"
            )

            print(
                f"Monitoring Window: {time_label}"
            )

            # ------------------------------------------------
            # Build combined report
            # ------------------------------------------------

            combined_report = []

            for d in delayed_files:

                combined_report.append(
                    {
                        "name": d["name"],
                        "status": "MISSING / NOT RECEIVED",
                        "time": "N/A",
                        "date": now.strftime(
                            "%d-%b-%Y"
                        ),
                        "size": "0 MB",
                        "filename": "None"
                    }
                )

            combined_report.extend(
                arrived_files
            )

            # ------------------------------------------------
            # Email
            # ------------------------------------------------

            subject = (
                "Server File Arrival Alert "
                f"[{time_label}]"
            )

            if combined_report:

                plain_text = build_plain_text(
                    combined_report,
                    "Server File Arrival Alert",
                    time_label
                )

                html_body = build_html_table(
                    combined_report,
                    "Server File Arrival Alert",
                    time_label
                )

            else:

                plain_text = (
                    "Hi Team,\n\n"
                    "No new files were received "
                    f"during {time_label}.\n\n"
                    "Thanks & Regards,\n"
                    "TEAM SMG"
                )

                html_body = f"""
                <html>
                <body style="
                    font-family: Arial, sans-serif;
                    font-size: 12pt;
                ">

                <p>Hi Team,</p>

                <p>
                No new files were received on the server
                during <b>{time_label}</b>.
                </p>

                <p>
                Thanks & Regards,<br>
                <b>TEAM SMG</b>
                </p>

                </body>
                </html>
                """

            send_email(
                subject,
                plain_text,
                html_body
            )

            # ------------------------------------------------
            # WhatsApp Image
            # ------------------------------------------------

            if combined_report:

                image_file = os.path.join(
                    IMAGE_FOLDER,
                    f"sftp_hourly_"
                    f"{now.strftime('%Y%m%d_%H%M%S')}.jpg"
                )

                create_summary_image(
                    combined_report,
                    f"SFTP FILE MONITORING - {time_label}",
                    image_file
                )

                caption = create_whatsapp_caption(
                    combined_report,
                    f"SFTP FILE MONITORING - {time_label}"
                )

                send_green_api_image(
                    GREEN_CHAT_ID,
                    image_file,
                    caption
                )

                try:
                    os.remove(image_file)
                except Exception:
                    pass

            else:

                # Text message only when there is no report data
                no_file_message = (
                    "📊 *SFTP FILE MONITORING*\n\n"
                    f"⏰ Window: {time_label}\n\n"
                    "ℹ️ No new files were received "
                    "during this period.\n\n"
                    "Thanks & Regards,\n"
                    "*TEAM SMG*"
                )

                send_green_api_whatsapp(
                    GREEN_CHAT_ID,
                    no_file_message
                )

    except Exception as e:

        print(
            "=" * 70
        )

        print(
            "CRITICAL ERROR:",
            str(e)
        )

        print(
            "=" * 70
        )

        # Optional WhatsApp critical error alert
        try:

            error_message = (
                "🚨 *SFTP MONITORING SCRIPT ERROR*\n\n"
                f"Time: {now.strftime('%d-%b-%Y %I:%M %p')}\n"
                f"Error: {str(e)}\n\n"
                "Please check the monitoring server/script."
            )

            send_green_api_whatsapp(
                GREEN_CHAT_ID,
                error_message
            )

        except Exception:
            pass

        raise

    finally:

        if ssh_client:

            try:
                ssh_client.close()
            except Exception:
                pass

        print(
            "SFTP FILE MONITORING COMPLETED."
        )
