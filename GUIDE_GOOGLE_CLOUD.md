# Покроковий запуск Pulsar Air Bot у Google Cloud (24/7)

Ця інструкція допоможе розгорнути бота на безкоштовній віртуальній машині Google Cloud (`e2-micro`, Always Free) для цілодобової роботи.

---

## Крок 1. Створення бота у `@BotFather`

1. Відкрийте у Telegram чат із `@BotFather`.
2. Надішліть команду `/newbot`.
3. Введіть назву бота (наприклад, `Pulsar Air`) та його username (має закінчуватися на `bot`, наприклад `pulsar_air_sales_bot`).
4. Скопіюйте виданий **HTTP API Token** (виглядає як `1234567890:AAH...`) — він знадобиться для `TELEGRAM_BOT_TOKEN`.

---

## Крок 2. Додавання бота у спільну групу Олега та Слави

1. Відкрийте вашу спільну Telegram-групу (де мають з'являтися нові заявки).
2. Натисніть на назву групи → **Додати учасників** → знайдіть створеного бота за `@username` та додайте його.
3. Поки що не потрібно змінювати налаштування приватності в `@BotFather` — команда `/chatid` спрацює у групі навіть із увімкненим **Privacy Mode** (бот бачить команди зі слешем `/`).

---

## Крок 3. Створення або запуск VM у Google Cloud

На своєму комп'ютері (де налаштований `gcloud CLI`) виконайте з кореня проєкту:

```bash
cd ~/pulsar-air-bot
bash deploy/provision_gcp_vm.sh
```

Скрипт автоматично:
- перевірить, чи існує VM `pulsar-air-bot-vm` у проєкті `vm-fb-bot` (зона `us-central1-a`);
- якщо VM зупинена — запустить її;
- якщо VM ще не існує — створить Always Free інстанс `e2-micro` з диском `20GB pd-standard` на Ubuntu 24.04 LTS (без зайвих портів HTTP/HTTPS, адже Telegram polling працює лише через вихідний HTTPS).

За потреби параметри можна перевизначити змінними середовища:

```bash
PROJECT_ID=my-project ZONE=us-central1-a VM_NAME=pulsar-air-bot-vm bash deploy/provision_gcp_vm.sh
```

---

## Крок 4. Завантаження коду на VM

Підключіться до VM або скопіюйте файли через `gcloud compute scp` / `git clone`.

**Варіант А — через `git clone` (якщо репозиторій на GitHub):**

```bash
gcloud compute ssh pulsar-air-bot-vm --project=vm-fb-bot --zone=us-central1-a
git clone https://github.com/onagorniy-ui/pulsar-air-bot.git ~/pulsar-air-bot
cd ~/pulsar-air-bot
```

**Варіант Б — копіювання локальної папки з Mac через `gcloud compute scp`:**

```bash
gcloud compute scp --recurse \
  /Users/oleg/pulsar-air-bot \
  pulsar-air-bot-vm:~/ \
  --project=vm-fb-bot --zone=us-central1-a
```

*(Якщо копіюєте локальну папку, переконайтеся, що не переносите зайві `.venv` чи локальні `.db` файли.)*

---

## Крок 5. Налаштування `.env` та запуск сервісу

На VM перейдіть у каталог проєкту та запустіть скрипт налаштування (без `sudo`):

```bash
cd ~/pulsar-air-bot
bash deploy/setup_ubuntu.sh
```

Скрипт автоматично:
- виставить часовий пояс `Europe/Kyiv`;
- налаштує 1 ГБ swap (`/swapfile`) для стабільної роботи на 1 ГБ RAM;
- встановить Python-залежності у `.venv` та створить папку `data/`;
- створить `systemd`-сервіс `pulsar-air-bot.service`;
- інтерактивно запитає:
  1. `TELEGRAM_BOT_TOKEN` — вставте токен від `@BotFather` (обов'язково);
  2. `ADMIN_USER_IDS` — ваш Telegram ID та ID Слави через кому (дізнатися ID можна через `@userinfobot` або пізніше командою `/chatid`);
  3. `ADMIN_GROUP_CHAT_ID` — на першому запуску можна натиснути `Enter` і додати його на наступному кроці;
- збереже `.env` із правами `600` і запустить бота 24/7.

> Якщо потрібно спершу підготувати середовище без введення токена (наприклад, для автоматичного образу), можна запустити `bash deploy/setup_ubuntu.sh --prepare-only`, а потім виконати `bash deploy/setup_ubuntu.sh`.

---

## Крок 6. Отримання `ADMIN_GROUP_CHAT_ID` через `/chatid`

1. Перейдіть у спільну Telegram-групу Олега та Слави, куди ви додали бота.
2. Надішліть у чат групи команду:
   ```
   /chatid
   ```
   *(Команда працює навіть із увімкненим Privacy Mode у `@BotFather`.)*
3. Бот відповість числовим ID групи (для супергруп він починається з `-100...`, наприклад `-1001234567890`).
   *(Так само надішліть `/chatid` боту в особисті повідомлення, якщо ще не вказали свій ID та ID Слави для `ADMIN_USER_IDS`.)*
4. На VM відкрийте `.env` і впишіть значення:
   ```bash
   nano ~/pulsar-air-bot/.env
   ```
   Перевірте рядки:
   ```env
   ADMIN_GROUP_CHAT_ID=-1001234567890
   ADMIN_USER_IDS=123456789,987654321
   ```
5. Перезапустіть сервіс, щоб бот підхопив оновлений `.env`:
   ```bash
   sudo systemctl restart pulsar-air-bot
   ```

---

## Крок 7. Як оновлювати код у майбутньому

**Якщо проєкт розгорнуто через Git:**

```bash
gcloud compute ssh pulsar-air-bot-vm --project=vm-fb-bot --zone=us-central1-a
cd ~/pulsar-air-bot
git pull
.venv/bin/pip install -r requirements.txt
sudo systemctl restart pulsar-air-bot
```

**Якщо оновлюєте файли з Mac через `gcloud compute scp`:**

```bash
gcloud compute scp --recurse \
  /Users/oleg/pulsar-air-bot/bot \
  /Users/oleg/pulsar-air-bot/assets \
  /Users/oleg/pulsar-air-bot/requirements.txt \
  pulsar-air-bot-vm:~/pulsar-air-bot/ \
  --project=vm-fb-bot --zone=us-central1-a
```

Після копіювання на VM виконайте:

```bash
cd ~/pulsar-air-bot
.venv/bin/pip install -r requirements.txt
sudo systemctl restart pulsar-air-bot
```

---

## Корисні команди

### На сервері (VM)

- Перевірити статус сервісу:
  ```bash
  sudo systemctl status pulsar-air-bot
  ```
- Дивитися логи в реальному часі:
  ```bash
  sudo journalctl -u pulsar-air-bot -f
  ```
- Перевірити пам'ять та swap:
  ```bash
  free -h
  ```
- Перезапустити або зупинити бота:
  ```bash
  sudo systemctl restart pulsar-air-bot
  sudo systemctl stop pulsar-air-bot
  ```

### У Telegram (для адмінів з `ADMIN_USER_IDS`)

- `/stats` — коротка статистика лідів за статусами та мовами;
- `/export` — вивантаження всіх лідів у CSV-файл;
- `/server` — інформація про навантаження сервера, RAM, диск та аптайм;
- `/chatid` — показати ID поточного чату або групи.
