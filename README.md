# GSM Assignment Alert System

Full automation for the project spec: a Termux-hosted service that logs into
Microsoft (Teams/Outlook/To Do), checks pending assignments on a schedule,
and calls the student's own phone to read them out via TTS.

## File map

| File | Role |
|---|---|
| `app.py` | Flask app: registration page, OAuth login/callback, boots the scheduler |
| `config.py` | All settings: Azure AD credentials, reminder times, DB path |
| `database.py` | SQLite storage for users, phone numbers, token cache |
| `auth.py` | MSAL OAuth 2.0 login + silent token refresh |
| `graph_api.py` | Pulls pending tasks from Microsoft Graph (`/me/todo/...`) |
| `alert.py` | Builds the voice message, fires `termux-telephony-call` + `termux-tts-speak` |
| `scheduler.py` | APScheduler cron jobs at the weekday/weekend reminder times |
| `templates/` | Registration and success web pages |
| `run.sh` | One-command Termux launcher |

## 1. Register an Azure AD app (one-time, on any computer)

1. Go to https://portal.azure.com -> **App registrations** -> **New registration**.
2. Name it (e.g. "GSM Assignment Alerts"), leave account type as "any org directory and personal accounts".
3. Redirect URI: platform **Web**, value `http://localhost:5000/callback`.
4. After creation, copy the **Application (client) ID** into `config.py` (`CLIENT_ID`).
5. Under **API permissions**, add delegated permissions `User.Read` and `Tasks.Read`, then click "Grant admin consent" if you have an org account (personal Microsoft accounts don't need this step).
6. Leave `CLIENT_SECRET` empty — this app uses the public client (no secret) flow, which is correct for a device-hosted app like this.

## 2. Set up Termux on the Android phone

```bash
pkg update && pkg upgrade -y
pkg install python termux-api git -y
termux-setup-storage
```

Also install the **Termux:API** companion app (F-Droid or Play Store) — the
`pkg install termux-api` package only provides the command-line bridge, the
companion app is what actually grants call/TTS permissions.

Grant the Termux:API app "Phone" permission in Android Settings, or calls will fail silently.

## 3. Install the project

Copy this folder onto the phone (e.g. via `git clone`, `termux-setup-storage`
+ file copy, or `scp`), then:

```bash
cd gsm_alert_system
pip install -r requirements.txt
```

## 4. Run it

```bash
bash run.sh
```

This starts:
- the Flask web server on `http://localhost:5000` (registration + Microsoft login)
- the background APScheduler, which fires the checks at:
  - **Weekdays**: 11:01 AM, 6:00 PM, 8:45 PM
  - **Weekends**: 10:00 AM, 6:00 PM, 8:45 PM

Open `http://localhost:5000` in the phone's browser, register with a name
and `+91XXXXXXXXXX` number, and sign in with the Microsoft account whose
Teams/Outlook/To Do tasks should be monitored.

To keep this running in the background reliably, use `termux-wake-lock`
before starting, and consider Termux's `termux-services` / a `tmux`
session so the process survives the terminal closing.

## 5. How the automation runs end-to-end

1. Student registers name + phone on the local web page and signs in with Microsoft (OAuth 2.0, via MSAL). The access/refresh token pair is stored (serialized) in `alert_system.db`.
2. APScheduler wakes up at each configured time slot.
3. For every registered user, the app silently refreshes their access token (no re-login needed) and calls Microsoft Graph's `/me/todo/lists` + `/me/todo/lists/{id}/tasks` to pull incomplete tasks with due dates.
4. Tasks are bucketed into **due today** / **due tomorrow**.
5. If anything is pending, `termux-telephony-call` dials the student's own SIM, followed by `termux-tts-speak` reading:
   > "Alert for [Student Name]! Assignments due today: [...]. Assignments due tomorrow: [...]. Please complete them on time."
6. If nothing is due, that slot is silently skipped.

## Notes / extension points

- The spec's "Microsoft Teams and Outlook" assignments surface through Microsoft To Do or Planner depending on tenant configuration — `graph_api.py` currently reads To Do; swap in `/me/planner/tasks` for Planner-based class assignments if your tenant uses that instead.
- `TERMUX_LIVE=0` runs in dry-run mode (prints instead of calling) for testing on a laptop before deploying to the phone.
- Multiple students can register; the scheduler loops over every row in the `users` table each run.
