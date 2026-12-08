export default {
  async fetch(request, env) {
    if (request.method !== "POST") return new Response("ok");
    const update = await request.json();
    const message = update.message;
    if (!message?.text) return new Response("ok");

    const allowed = (env.ALLOWED_TELEGRAM_USERS || "").split(",").map(x => x.trim()).filter(Boolean);
    if (!allowed.length || allowed.includes("YOUR_TELEGRAM_USER_ID") || !allowed.includes(String(message.from?.id))) {
      await telegram(env, "sendMessage", { chat_id: message.chat.id, text: "Bot setup is almost complete. Send the owner Telegram ID to the deployment setup." });
      return new Response("not configured", { status: 403 });
    }

    const parts = message.text.trim().split(/\s+/);
    const isAdd = parts[0] === "/add";
    const rawUrl = isAdd ? parts[1] : parts[0];
    const durationArg = isAdd ? parts[2] : parts[1];
    if (!rawUrl) {
      await telegram(env, "sendMessage", { chat_id: message.chat.id, text: "Usage: /add MEETING_URL 180" });
      return new Response("ok");
    }
    const url = rawUrl.startsWith("http://") || rawUrl.startsWith("https://") ? rawUrl : `https://${rawUrl}`;
    if (!/^(https:\/\/)?(www\.)?(zoom\.us|meet\.google\.com)\//i.test(url)) {
      await telegram(env, "sendMessage", { chat_id: message.chat.id, text: "Use a Zoom or Google Meet link." });
      return new Response("ok");
    }
    const duration = durationArg ? Math.max(1, Math.min(Number(durationArg), 360)) : 0;
    const jobId = `${Date.now()}-${message.from?.id || "user"}`;
    const dispatch = await fetch(`https://api.github.com/repos/${env.GITHUB_OWNER}/${env.GITHUB_REPO}/dispatches`, {
      method: "POST",
      headers: { "Authorization": `Bearer ${env.GITHUB_TOKEN}`, "Accept": "application/vnd.github+json", "User-Agent": "meeting-recorder-worker" },
      body: JSON.stringify({ event_type: "meeting_record", client_payload: { url, duration, job_id: jobId } })
    });
    if (!dispatch.ok) {
      await telegram(env, "sendMessage", { chat_id: message.chat.id, text: "Could not start the recording workflow." });
      return new Response("github dispatch failed", { status: 502 });
    }
    await telegram(env, "sendMessage", { chat_id: message.chat.id, text: duration ? `Queued recording ${jobId} for ${duration} minutes.` : `Queued recording ${jobId} until the meeting ends.` });
    return new Response("ok");
  }
};

async function telegram(env, method, body) {
  return fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/${method}`, {
    method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body)
  });
}
