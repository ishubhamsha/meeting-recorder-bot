# Card-free deployment

## GitHub repository secrets

Add these repository secrets under **Settings → Secrets and variables → Actions**:

```text
TELEGRAM_BOT_TOKEN
TELEGRAM_CHANNEL_ID       = @imeetmee
GOOGLE_TOKEN_JSON         = contents of data/google-token.json
```

Make the repository public so standard GitHub-hosted Actions usage remains free. Keep the secrets in GitHub Secrets, not in source files.

## Cloudflare Worker

Install Wrangler, edit `wrangler.toml`, then deploy:

```bash
npm install -g wrangler
wrangler login
wrangler secret put TELEGRAM_BOT_TOKEN
wrangler secret put GITHUB_TOKEN
wrangler secret put GITHUB_OWNER
wrangler secret put GITHUB_REPO
wrangler secret put ALLOWED_TELEGRAM_USERS
wrangler deploy
```

Set the Telegram webhook after deployment:

```text
https://api.telegram.org/botBOT_TOKEN/setWebhook?url=WORKER_URL
```

Then send the bot:

```text
/add https://meet.google.com/MEETING_CODE 180
```

Omit the duration to record until the meeting ends, with a 360-minute safety cap:

```text
https://meet.google.com/MEETING_CODE
```
