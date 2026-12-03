#!/bin/bash
set -eu
cd "$(dirname "$0")"
umask 077
cat > runtime.env <<'EOF'
route:
  receiver: local
  group_by: [alertname, severity]
  group_wait: 10s
  group_interval: 30s
  repeat_interval: 5m
receivers:
  - name: local
EOF
if [[ -f telegram.env ]]; then
  source telegram.env
  [[ "$TELEGRAM_BOT_TOKEN" =~ ^[0-9]+:[A-Za-z0-9_-]+$ ]]
  [[ "$TELEGRAM_CHAT_ID" =~ ^-?[0-9]+$ ]]
  printf '%s' "$TELEGRAM_BOT_TOKEN" > token.env
  sed -i 's/receiver: local/receiver: telegram/;s/name: local/name: telegram/' runtime.env
  cat >> runtime.env <<EOF
    telegram_configs:
      - bot_token_file: /etc/alertmanager/token.env
        chat_id: $TELEGRAM_CHAT_ID
        send_resolved: true
EOF
fi
