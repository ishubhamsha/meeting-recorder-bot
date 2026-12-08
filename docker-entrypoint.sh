#!/usr/bin/env bash
set -e
Xvfb "${DISPLAY:-:99}" -screen 0 1280x720x24 -ac +extension GLX +render -noreset >/tmp/xvfb.log 2>&1 &
pulseaudio --system --disallow-exit --exit-idle-time=-1 >/tmp/pulseaudio.log 2>&1 &
sleep 2
exec "$@"
