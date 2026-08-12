"""
Fires the actual GSM phone call + reads out the assignment reminder
using the Termux:API package.

Requires (inside Termux):
    pkg install termux-api
    (and install the Termux:API companion app from F-Droid/Play Store)
"""

import subprocess
import config


def build_message(student_name: str, due_today: list[str], due_tomorrow: list[str]) -> str:
    today_part = ", ".join(due_today) if due_today else "none"
    tomorrow_part = ", ".join(due_tomorrow) if due_tomorrow else "none"
    return (
        f"Alert for {student_name}! "
        f"Assignments due today: {today_part}. "
        f"Assignments due tomorrow: {tomorrow_part}. "
        f"Please complete them on time."
    )


def place_call_and_speak(phone_number: str, message: str):
    """
    Dials the student's own phone via the SIM in the Termux host device,
    then speaks the reminder using text-to-speech once the call is placed.
    """
    if not config.TERMUX_LIVE:
        print(f"[DRY RUN] Would call {phone_number} and say: {message}")
        return

    subprocess.run(["termux-telephony-call", phone_number], check=True)
    subprocess.run(["termux-tts-speak", message], check=True)
