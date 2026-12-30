#!/usr/bin/env bash
set -euo pipefail

PREPARE_ONLY=false
for arg in "$@"; do
    case "$arg" in
        --prepare-only)
            PREPARE_ONLY=true
            ;;
        *)
            echo "[ПОМИЛКА] Невідомий параметр: $arg"
            echo "Використання: bash $0 [--prepare-only]"
            exit 1
            ;;
    esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

if [ "${EUID:-$(id -u)}" -eq 0 ]; then
    echo "[ПОМИЛКА] Запускайте цей скрипт БЕЗ sudo:"
    echo "  bash $SCRIPT_DIR/setup_ubuntu.sh"
    exit 1
fi

CURRENT_USER="$USER"
CURRENT_GROUP="$(id -gn "$CURRENT_USER")"

echo "============================================================"
echo "  Налаштування Pulsar Air Bot (Ubuntu 22.04 / 24.04 LTS)"
echo "============================================================"
echo "  Каталог проєкту: $APP_DIR"
echo ""

# Часовий пояс України (щоб дати у логах та базі лідів відповідали Києву)
sudo timedatectl set-timezone Europe/Kyiv || true

# Фіксуємо NOPASSWD sudo для поточного користувача (щоб Google Cloud Browser SSH не забирав sudo)
if [ ! -f "/etc/sudoers.d/99-$CURRENT_USER" ]; then
    echo "$CURRENT_USER ALL=(ALL:ALL) NOPASSWD: ALL" | sudo tee "/etc/sudoers.d/99-$CURRENT_USER" >/dev/null
    sudo chmod 440 "/etc/sudoers.d/99-$CURRENT_USER"
fi

# 1. Налаштування 1 ГБ Swap (/swapfile) для стабільної роботи e2-micro (1 ГБ RAM)
echo "[1/5] Перевірка та налаштування 1 ГБ Swap (/swapfile)..."
if swapon --show=NAME --noheadings | grep -qx "/swapfile"; then
    echo "  -> /swapfile вже активний."
else
    if [ ! -f /swapfile ]; then
        sudo fallocate -l 1G /swapfile
        sudo chmod 600 /swapfile
        sudo mkswap /swapfile
    else
        sudo chmod 600 /swapfile
    fi
    sudo swapon /swapfile
fi

if ! grep -qE '^/swapfile\s' /etc/fstab; then
    echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
    echo "  -> Додано /swapfile до /etc/fstab."
fi

if [ ! -f /etc/sysctl.d/99-swappiness.conf ] || ! grep -q '^vm.swappiness=15$' /etc/sysctl.d/99-swappiness.conf; then
    echo 'vm.swappiness=15' | sudo tee /etc/sysctl.d/99-swappiness.conf >/dev/null
    sudo sysctl -p /etc/sysctl.d/99-swappiness.conf >/dev/null
    echo "  -> Встановлено vm.swappiness=15."
fi

# 2. Мінімальні системні пакети
echo "[2/5] Встановлення системних пакетів..."
sudo apt-get update
sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y \
    python3-venv \
    python3-pip \
    sqlite3 \
    git \
    curl \
    ca-certificates

# 3. Віртуальне середовище Python та каталог даних
echo "[3/5] Налаштування Python .venv та залежностей..."
if [ ! -d "$APP_DIR/.venv" ]; then
    python3 -m venv "$APP_DIR/.venv"
fi
"$APP_DIR/.venv/bin/pip" install --upgrade pip
"$APP_DIR/.venv/bin/pip" install -r "$APP_DIR/requirements.txt"

mkdir -p "$APP_DIR/data"

# 4. Налаштування systemd сервісу
echo "[4/5] Налаштування systemd сервісу (pulsar-air-bot.service)..."
sudo tee /etc/systemd/system/pulsar-air-bot.service >/dev/null <<EOF
[Unit]
Description=Pulsar Air Telegram Sales Bot
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$CURRENT_USER
Group=$CURRENT_GROUP
WorkingDirectory=$APP_DIR
Environment=PYTHONUNBUFFERED=1
ExecStart=$APP_DIR/.venv/bin/python -m bot.main
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# 5. Налаштування .env та запуск сервісу
echo "[5/5] Перевірка .env та запуск сервісу..."
ENV_FILE="$APP_DIR/.env"

if [ "$PREPARE_ONLY" = true ] && [ ! -f "$ENV_FILE" ]; then
    sudo systemctl daemon-reload
    echo ""
    echo "============================================================"
    echo "  Підготовку завершено (--prepare-only)."
    echo "============================================================"
    echo ""
    echo "Файл $ENV_FILE ще не створено, тому сервіс не запущено."
    echo "Наступний крок — введіть токен бота та запустіть сервіс командою:"
    echo "  bash $APP_DIR/deploy/setup_ubuntu.sh"
    echo ""
    exit 0
fi

if [ -f "$ENV_FILE" ]; then
    echo "  -> Файл $ENV_FILE вже існує. Пропускаємо інтерактивне створення."
else
    echo ""
    echo "Введіть налаштування для Telegram-бота (збережуться лише локально у .env):"
    TELEGRAM_BOT_TOKEN=""
    while [ -z "$TELEGRAM_BOT_TOKEN" ]; do
        read -r -p "  TELEGRAM_BOT_TOKEN (обов'язково, від @BotFather): " TELEGRAM_BOT_TOKEN
    done

    read -r -p "  ADMIN_USER_IDS (ID адмінів через кому, рекомендовано — можна Enter щоб пропустити): " ADMIN_USER_IDS
    read -r -p "  ADMIN_GROUP_CHAT_ID (ID спільної групи, можна Enter і додати пізніше через /chatid): " ADMIN_GROUP_CHAT_ID

    cat > "$ENV_FILE" <<EOF
TELEGRAM_BOT_TOKEN=$TELEGRAM_BOT_TOKEN
ADMIN_GROUP_CHAT_ID=$ADMIN_GROUP_CHAT_ID
ADMIN_USER_IDS=$ADMIN_USER_IDS
CONTACT_NAME=Олег Нагорний
CONTACT_PHONE=+380 50 441 26 39
CONTACT_EMAIL=o.nagorniy@gmail.com
PDF_PATH=assets/Pulsar_Air_UA.pdf
DB_PATH=data/pulsar_leads.db
EOF
    echo "  -> Файл .env створено."
fi
chmod 600 "$ENV_FILE"

sudo systemctl daemon-reload
sudo systemctl enable --now pulsar-air-bot.service

echo ""
echo "============================================================"
echo "  Готово! Сервіс pulsar-air-bot.service запущено."
echo "============================================================"
echo ""
echo "Корисні команди для перевірки:"
echo "  sudo systemctl status pulsar-air-bot"
echo "  sudo journalctl -u pulsar-air-bot -f"
echo ""
