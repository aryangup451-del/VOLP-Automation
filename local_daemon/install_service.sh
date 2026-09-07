#!/usr/bin/env bash
# Install and activate the VOLP auto-sync systemd user service

set -e

SERVICE_DIR="$HOME/.config/systemd/user"
mkdir -p "$SERVICE_DIR"

cp "$(dirname "$0")/volp-sync.service" "$SERVICE_DIR/volp-sync.service"

systemctl --user daemon-reload
systemctl --user enable volp-sync.service
systemctl --user restart volp-sync.service

echo "✅ volp-sync.service installed and started successfully!"
systemctl --user status volp-sync.service --no-pager
