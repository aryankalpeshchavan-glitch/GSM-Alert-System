#!/data/data/com.termux/files/usr/bin/bash
# Starts the GSM Assignment Alert System inside Termux.
# First-time setup:
#   pkg update && pkg install python termux-api -y
#   pip install -r requirements.txt
#   termux-setup-storage
#
# Grant the Termux:API app phone + notification permissions in Android settings
# before running this, or the calls/TTS will silently fail.

cd "$(dirname "$0")"
export TERMUX_LIVE=1
python app.py
