# Telegram Meeting Recorder Bot

Phone-first meeting recorder for Zoom and Google Meet. The Telegram bot runs on an always-on cloud VM, joins a meeting using a dedicated browser profile, records the virtual display with FFmpeg, uploads the MP4 to Google Drive, and posts the Drive link to a Telegram channel.

## Included

- `/add <meeting-url> [minutes]` from a phone
- SQLite queue and one-recording-at-a-time worker
- Zoom/Google Meet link detection
- Playwright browser automation with a persistent login profile
- FFmpeg screen/audio capture
- Google Drive upload
- Telegram status and completion messages
- Docker setup for an Oracle Cloud Always Free VM

## Card-free deployment

The recommended card-free deployment is in `worker/` plus `.github/workflows/record-meeting.yml`:

```text
Telegram → Cloudflare Worker → GitHub Actions → Google Drive → Telegram channel
```

Use `worker/README.md` for GitHub Secrets, Cloudflare deployment, and Telegram webhook setup. The VM/Docker files remain available for users who later choose a cloud VM.

## Setup

1. Create a Telegram bot with BotFather and copy the token.
2. Add the bot to the destination channel as an administrator with permission to post.
3. Create a Google Drive OAuth desktop client, download `credentials.json`, and run the one-time OAuth helper.
4. Create a separate Zoom or Google account for the recorder and log into it once in the Playwright profile.
5. Deploy to an Oracle Always Free VM with Docker, Xvfb, PulseAudio, and enough disk for the temporary MP4.

The recorder account appears as `Meeting Recorder`. Meeting access, waiting-room admission, passwords, host controls, and platform recording notices still apply.

## Commands

```text
/add https://meet.google.com/MEETING_CODE 180
/list
/status
/cancel JOB_ID
```

The bot queues the job, joins from the cloud VM, records, uploads to Drive, posts the Drive URL, and removes the temporary file.

## Docker

```bash
cp .env.example .env
docker compose build
docker compose run --rm bot python scripts/auth_google_drive.py
docker compose up -d
```

Keep the Playwright profile private because it contains the recorder account session. A three-hour recording can consume several GB of temporary disk and Drive storage.
