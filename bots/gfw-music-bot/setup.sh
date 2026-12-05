#!/usr/bin/env bash
# ==============================================================================
# GFw Music Bot - Automated VPS Setup & Service Installer
# ==============================================================================

set -e

# Color definitions
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

# Check root privileges
if [ "$EUID" -ne 0 ]; then
    echo -e "${RED}[ERROR] Please run this script as root or with sudo:${NC}"
    echo "  sudo bash setup.sh"
    exit 1
fi

# Detect absolute directory of the script
APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE_NAME="gfwmusicbot"

clear
echo -e "${CYAN}${BOLD}"
echo "  ╔═══════════════════════════════════════════════════════════╗"
echo "  ║                GFw Music Telegram Bot                     ║"
echo "  ║             Automated VPS Installation                    ║"
echo "  ╚═══════════════════════════════════════════════════════════╝"
echo -e "${NC}"
echo -e "${BLUE}[*] Project directory:${NC} ${APP_DIR}"
echo ""

# 1. Install System Dependencies
echo -e "${YELLOW}[1/6] Installing system prerequisites...${NC}"
apt-get update -qq
apt-get install -y -qq python3 python3-pip python3-venv ffmpeg curl git > /dev/null 2>&1
echo -e "${GREEN}[✔] Prerequisites installed successfully.${NC}"

# 2. Setup Virtual Environment
echo -e "${YELLOW}[2/6] Setting up Python virtual environment...${NC}"
cd "${APP_DIR}"

if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

"${APP_DIR}/venv/bin/pip" install --upgrade pip -q
echo -e "${GREEN}[✔] Virtual environment ready.${NC}"

# 3. Install Python Dependencies
echo -e "${YELLOW}[3/6] Installing Python packages from requirements.txt...${NC}"
"${APP_DIR}/venv/bin/pip" install -r requirements.txt -q
echo -e "${GREEN}[✔] Python requirements installed.${NC}"

# 4. Setup Data and Temp Directories
echo -e "${YELLOW}[4/6] Creating storage and cache directories...${NC}"
mkdir -p "${APP_DIR}/data/temp"
chmod -R 755 "${APP_DIR}/data"
echo -e "${GREEN}[✔] Storage directories initialized.${NC}"

# 5. Environment Configuration (.env)
echo -e "${YELLOW}[5/6] Checking configuration (.env)...${NC}"
if [ ! -f "${APP_DIR}/.env" ]; then
    echo -e "${CYAN}No .env file found. Creating from .env.example...${NC}"
    cp "${APP_DIR}/.env.example" "${APP_DIR}/.env"

    echo ""
    echo -e "${BOLD}Please enter your credentials below (press Enter to skip and configure later):${NC}"
    echo -e "${CYAN}💡 Hint: Get Telegram Bot Token from @BotFather${NC}"
    read -rp "Telegram Bot Token: " INPUT_BOT_TOKEN
    echo -e "${CYAN}💡 Hint: Get GFw Music Search API Key from @GFwAPIBOT on Telegram${NC}"
    read -rp "GFw Music API Key: " INPUT_API_KEY
    echo -e "${CYAN}💡 Hint: Get Admin Numeric Telegram ID from @userinfobot${NC}"
    read -rp "Admin User IDs (e.g. 12345678): " INPUT_ADMIN_IDS

    if [ -n "$INPUT_BOT_TOKEN" ]; then
        sed -i "s|^BOT_TOKEN=.*|BOT_TOKEN=${INPUT_BOT_TOKEN}|" "${APP_DIR}/.env"
    fi

    if [ -n "$INPUT_API_KEY" ]; then
        sed -i "s|^GFW_API_KEY=.*|GFW_API_KEY=${INPUT_API_KEY}|" "${APP_DIR}/.env"
    fi

    if [ -n "$INPUT_ADMIN_IDS" ]; then
        sed -i "s|^ADMIN_IDS=.*|ADMIN_IDS=${INPUT_ADMIN_IDS}|" "${APP_DIR}/.env"
    fi

    echo -e "${GREEN}[✔] .env file configured.${NC}"
else
    echo -e "${GREEN}[✔] Existing .env file found.${NC}"
fi

# 6. Create and Start Systemd Service
echo -e "${YELLOW}[6/6] Configuring systemd background service...${NC}"
cat <<EOF > /etc/systemd/system/${SERVICE_NAME}.service
[Unit]
Description=GFw Music Telegram Bot Daemon
Documentation=https://t.me/GFwMusicBot
After=network.target network-online.target
Wants=network-online.target

[Service]
Type=simple
User=root
WorkingDirectory=${APP_DIR}
ExecStart=${APP_DIR}/venv/bin/python main.py
Restart=always
RestartSec=5
StandardOutput=journal
StandardError=journal
SyslogIdentifier=${SERVICE_NAME}

# Resource limits
LimitNOFILE=65536
KillMode=process
TimeoutStopSec=15

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable ${SERVICE_NAME} > /dev/null 2>&1
systemctl restart ${SERVICE_NAME}

echo ""
echo -e "${GREEN}${BOLD}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}${BOLD}      🎉 GFw Music Bot successfully installed and started!     ${NC}"
echo -e "${GREEN}${BOLD}═══════════════════════════════════════════════════════════════${NC}"
echo ""
echo -e "${BOLD}Management commands:${NC}"
echo -e "  • Check status:      ${CYAN}systemctl status ${SERVICE_NAME}${NC}"
echo -e "  • View live logs:    ${CYAN}journalctl -u ${SERVICE_NAME} -f${NC}"
echo -e "  • Restart bot:       ${CYAN}systemctl restart ${SERVICE_NAME}${NC}"
echo -e "  • Stop bot:          ${CYAN}systemctl stop ${SERVICE_NAME}${NC}"
echo -e "  • Edit config:       ${CYAN}nano ${APP_DIR}/.env${NC}"
echo ""
