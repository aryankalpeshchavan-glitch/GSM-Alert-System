"""
Schedules the recurring assignment checks:
    Weekdays (Mon-Fri): 11:01, 18:00, 20:45
    Weekends (Sat-Sun): 10:00, 18:00, 20:45

For every registered student, this:
    1. silently refreshes their MSAL access token
    2. fetches pending tasks from Microsoft Graph
    3. builds the voice message
    4. places the GSM call and speaks the reminder via Termux:API
"""

import msal
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

import config
import database
import auth
import graph_api
import alert


def run_check_for_all_users():
    users = database.get_all_users()
    print(f"[scheduler] Running assignment check for {len(users)} user(s)")

    for user in users:
        try:
            _check_and_alert_user(user)
        except Exception as exc:  # keep one failing user from stopping the batch
            print(f"[scheduler] Failed for {user['name']}: {exc}")


def _check_and_alert_user(user: dict):
    cache = msal.SerializableTokenCache()
    cache.deserialize(user["token_cache"])

    token_result = auth.acquire_token_silent(cache)
    if not token_result or "access_token" not in token_result:
        print(f"[scheduler] Could not refresh token for {user['name']}, skipping (re-login needed)")
        return

    if cache.has_state_changed:
        database.update_token_cache(user["ms_account_id"], cache.serialize())

    due_today, due_tomorrow = graph_api.get_pending_assignments(token_result["access_token"])

    if not due_today and not due_tomorrow:
        print(f"[scheduler] No pending assignments for {user['name']}")
        return

    message = alert.build_message(user["name"], due_today, due_tomorrow)
    alert.place_call_and_speak(user["phone_number"], message)
    print(f"[scheduler] Alert sent to {user['name']} ({user['phone_number']})")


def start_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler()

    for hour, minute in config.WEEKDAY_TIMES:
        scheduler.add_job(
            run_check_for_all_users,
            CronTrigger(day_of_week="mon-fri", hour=hour, minute=minute),
            id=f"weekday-{hour}-{minute}",
        )

    for hour, minute in config.WEEKEND_TIMES:
        scheduler.add_job(
            run_check_for_all_users,
            CronTrigger(day_of_week="sat,sun", hour=hour, minute=minute),
            id=f"weekend-{hour}-{minute}",
        )

    scheduler.start()
    print("[scheduler] Started. Jobs:")
    for job in scheduler.get_jobs():
        print(f"  - {job.id}: next run {job.next_run_time}")
    return scheduler
