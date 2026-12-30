"""Internationalization strings and helpers for the Pulsar Air Telegram bot."""

from __future__ import annotations

from typing import Any

SUPPORTED_LANGS: tuple[str, ...] = ("uk", "en")  # , "ru"
DEFAULT_LANG: str = "uk"

TASK_TYPE_KEYS: tuple[str, ...] = ("new_fast", "migration", "consult")
CHANNEL_COUNT_KEYS: tuple[str, ...] = ("1", "2", "3_5", "6_plus")
FEATURE_KEYS: tuple[str, ...] = (
    "playout",
    "graphics",
    "ingest",
    "redundancy",
    "managed_ops",
    "scte35",
    "live",
)

_LANG_DISPLAY_NAMES: dict[str, str] = {
    "uk": "🇺🇦 Українська",
    "en": "🇬🇧 English",
    # "ru": "🇷🇺 Русский",
}

STRINGS: dict[str, dict[str, str]] = {
    "uk": {
        # Language & Welcome
        "choose_lang_prompt": (
            "<b>Pulsar Air</b> (Galaxy Solutions) — керований 24/7 плейаут у дата-центрі від 500 EUR/міс.\n"
            "Managed 24/7 data-center playout from 500 EUR/mo.\n\n"
            "🌐 Оберіть мову / Choose your language:"
        ),
        "lang_saved": "✅ Мову збережено: <b>Українська</b>.",
        "welcome_text": (
            "<b>Pulsar Air</b> від <b>Galaxy Solutions</b> — керований 24/7 playout-комплекс у дата-центрі "
            "з керуванням із браузера.\n\n"
            "Запуск і масштабування <b>FAST</b> та тематичних телеканалів без купівлі серверів, "
            "окремих ліцензій та власної інфраструктурної команди:\n"
            "• <b>від 500 EUR/міс</b> за канал у мережі 3+ (або <b>700 EUR/міс</b> за 1 канал «під ключ»)\n"
            "• <b>PulsarHTML 2D/3D-графіка</b> та <b>MoonIngest</b> уже в тарифі\n"
            "• <b>GPU-сервери (NVIDIA RTX 4000)</b>, <b>SLA 99.5%</b> та безризиковий запуск за <b>2 дні</b> "
            "без зупинки поточного ефіру\n\n"
            "Оберіть розділ нижче або замовте 20-хвилинне демо."
        ),
        "menu_hint": "Оберіть потрібний розділ у меню нижче 👇",
        "unknown_text": (
            "Не розпізнав запит. Скористайтеся меню нижче, натисніть <b>«📅 Замовити демо»</b> для прорахунку "
            "або <b>«💬 Задати питання»</b> для швидкої відповіді."
        ),
        # Main Menu ReplyKeyboard buttons
        "btn_demo": "📅 Замовити демо",
        "btn_pricing": "💰 Тарифи і економіка",
        "btn_how": "⚙️ Як це працює",
        "btn_case": "📺 Кейс і міграція",
        "btn_pdf": "📄 PDF-презентація",
        "btn_ask": "💬 Задати питання",
        "btn_lang": "🌐 Мова / Language",
        # Info sections + PDF + CTA
        "pricing_text": (
            "<b>💰 Тарифи і економіка Pulsar Air</b>\n\n"
            "<b>1. Канал «Під ключ» — 700 EUR / міс</b>\n"
            "• Playout 24/7, MAM та браузерне планування\n"
            "• MoonIngest і транскодування (NVIDIA NVENC)\n"
            "• <b>1 000 годин</b> сховища контенту\n"
            "• 1 ліцензія 2D/3D-графіки <b>PulsarHTML</b>\n"
            "• Виділена 24/7 GPU-інфраструктура, техпідтримка, <b>SLA 99.5%</b>\n\n"
            "<b>2. Мережа 3+ каналів — від 500 EUR / міс за канал</b>\n"
            "• Усе зі стандарту «Під ключ» + централізоване керування мережею каналів\n\n"
            "<b>📉 Реальна економія (ROI)</b>\n"
            "• Проти бюджету 1 000 EUR/канал на тарифі мережі 3+ (500 EUR/міс) — економія "
            "<b>до 6 000 EUR/рік</b> на 1 каналі (<b>до 18 000 EUR/рік</b> для мережі з 3 каналів).\n"
            "• Проти хмарних стеків на кшталт <i>Veset Nimbus Standard</i> "
            "(від $999/міс + AWS ~$800–1 100/міс окремо) — економія <b>11 000+ EUR/рік</b> навіть на одному каналі. "
            "При цьому <b>PulsarHTML 2D/3D-графіка</b> та <b>MoonIngest</b> уже в тарифі — на відміну від "
            "урізаних FAST-конструкторів.\n\n"
            "<b>➕ Додаткові опції</b>\n"
            "• <b>Інженерна підтримка (200 EUR / міс)</b> — виділений інженер та допомога із шаблонами\n"
            "• Додаткове робоче місце <b>PulsarHTML — 35 EUR / міс</b>\n"
            "• Гаряче резервування <b>1+1 — за запитом</b>\n\n"
            "<i>Доставка: SRT (primary &amp; backup), RTMP, HLS на OTT-платформи та головні станції. "
            "Функції CDN не входять у тариф.</i>\n\n"
            "Отримайте точний прорахунок під вашу кількість каналів за 1 хвилину 👇"
        ),
        "how_it_works_text": (
            "<b>⚙️ Як працює Pulsar Air (4 кроки в браузері)</b>\n\n"
            "<b>1. Завантаження + MoonIngest</b>\n"
            "SFTP або Watch Folder: автоперевірка кодеків і аудіо, пакетна гучність та "
            "<b>NVIDIA NVENC</b>-транскодування (Full HD, напр. 1080p25/50/60) — уже в тарифі.\n\n"
            "<b>2. Планування ефіру без помилок</b>\n"
            "<b>Mark In/Out</b> і субкліпи без перекодування, тижневий календар із контролем прогалин та "
            "експорт EPG (<b>XMLTV / CSV</b>).\n\n"
            "<b>3. 2D/3D-графіка PulsarHTML</b>\n"
            "WebGL і автопромо за розкладом із захищеними полями — оператори оновлюють тексти без ризику "
            "зламати верстку.\n\n"
            "<b>4. Playout 24/7</b>\n"
            "Безпечний перехід <b>Cue → Take</b> лише після статусу <b>READY</b>, наскрізні логотипи, "
            "ролі доступу та виходи SRT, RTMP, HLS.\n\n"
            "<b>🖥 Інфраструктура та SLA 99.5%</b>\n"
            "Виділений сервер <b>NVIDIA RTX 4000</b>, ізольована VM, моніторинг і цілодобове реагування та "
            "відновлення 24/7. Ви керуєте контентом і сіткою — усе ДЦ-обслуговування на нас.\n\n"
            "<b>🗺 Дорожня карта</b>\n"
            "• <b>Зараз:</b> 24/7 VOD-канали\n"
            "• <b>Наступний реліз:</b> <b>SCTE-35</b> / SSAI\n"
            "• <b>Далі:</b> <b>Live Input</b> (студійні/подієві трансляції)"
        ),
        "case_text": (
            "<b>📺 Кейс і безризикова міграція</b>\n\n"
            "<b>Продакшн-кейс (NDA):</b>\n"
            "• <b>5 Full HD каналів 24/7 на 1 GPU-сервері</b>\n"
            "• Окрема сітка, 2D/3D-графіка та логотипи для кожного каналу\n"
            "• Доставка по <b>SRT</b>\n"
            "• <b>Результат:</b> компактна зміна операторів веде всі канали з одного вікна — "
            "без окремого інфраструктурного інженера на кожен канал\n\n"
            "<b>🔄 Міграція з zero downtime — запуск за 2 дні</b>\n"
            "1. Перевіряємо ваші тестові файли та параметри потоку\n"
            "2. Приймаємо стартовий пакет контенту через SFTP\n"
            "3. Піднімаємо паралельний тестовий потік і тестуємо разом із вами\n"
            "4. Перемикаємо дистрибуцію на Pulsar Air без зупинки мовлення\n\n"
            "<i>Ваш поточний ефір працює безперервно, доки новий потік не пройде повну перевірку.</i>"
        ),
        "cta_book_demo": "📅 Замовити 20-хв демо",
        "cta_calc_pricing": "🧮 Прорахунок під мої канали",
        "cta_request_test": "🧪 Тестовий потік на наших файлах",
        "cta_quick_ask": "💬 Задати питання",
        "cta_get_pdf": "📄 Отримати PDF-презентацію",
        "cta_show_case": "📺 План міграції за 2 дні",
        "pdf_caption": (
            "📄 <b>Презентація Pulsar Air (Galaxy Solutions)</b> — економіка та ROI, архітектура, "
            "продакшн-кейс і план запуску за 2 дні.\n\n"
            "Готові обговорити ваші канали? Оберіть дію нижче 👇"
        ),
        "pdf_missing": (
            "📄 PDF-презентація тимчасово оновлюється. Залиште заявку на демо прямо в боті — "
            "і ми надішлемо актуальний файл та прорахунок під ваші канали."
        ),
        # Lead Brief (6 steps)
        "brief_intro": (
            "<b>📅 Замовлення 20-хвилинного демо та прорахунок</b>\n"
            "Це займе до 1 хвилини (6 коротких кроків)."
        ),
        "brief_step1_task": "<b>Крок 1/6.</b> Яке завдання зараз у пріоритеті?",
        "brief_task_new_fast": "🚀 Запуск нового FAST/ТВ-каналу",
        "brief_task_migration": "🔄 Міграція поточного каналу",
        "brief_task_consult": "💬 Консультація та прорахунок",
        "brief_step2_channels": "<b>Крок 2/6.</b> Скільки каналів плануєте запускати або переносити?",
        "brief_ch_1": "1",
        "brief_ch_2": "2",
        "brief_ch_3_5": "3–5",
        "brief_ch_6_plus": "6+",
        "brief_step3_features": (
            "<b>Крок 3/6.</b> Що найважливіше показати на демо?\n"
            "<i>Плейаут, MoonIngest і PulsarHTML уже входять у тариф. Оберіть потрібне або натисніть "
            "«Стандарт «Під ключ»».</i>"
        ),
        "brief_feat_playout": "📺 Плейаут (ядро та ефірна сітка)",
        "brief_feat_graphics": "🎨 Графіка PulsarHTML (2D/3D)",
        "brief_feat_ingest": "📥 MoonIngest + транскодування",
        "brief_feat_redundancy": "🛡 Гаряче резервування 1+1",
        "brief_feat_managed_ops": "👨‍💻 Інженерна підтримка (200 EUR/міс)",
        "brief_feat_scte35": "📢 SCTE-35 / SSAI (Roadmap)",
        "brief_feat_live": "🎥 Live Input (Roadmap)",
        "brief_feat_done": "✅ Готово",
        "brief_feat_none": "Не вказано",
        "brief_feat_standard_btn": "⚡ Стандарт «Під ключ» (далі ➡️)",
        "brief_feat_standard_value": "Стандарт «Під ключ» (плейаут + MoonIngest + PulsarHTML)",
        "brief_back_btn": "⬅️ Назад",
        "brief_step4_desc": (
            "<b>Крок 4/6.</b> Коротко опишіть поточний сетап, формати або запитання "
            "(надішліть текстом або натисніть «Пропустити»)."
        ),
        "brief_skip_desc": "⏭ Пропустити",
        "brief_desc_skipped": "Пропущено",
        "brief_step5_contact": (
            "<b>Крок 5/6.</b> Як із вами зв’язатися? Натисніть кнопку Telegram нижче (якщо доступна), "
            "поділіться номером або введіть телефон, @username чи email (відповімо протягом 1 робочого дня):"
        ),
        "brief_use_tg_btn": "💬 Зв’язатися в Telegram (@{username})",
        "brief_share_phone_btn": "📱 Поділитися номером",
        "brief_contact_empty": "Будь ласка, вкажіть коректний контакт (номер, @username або email).",
        "brief_step6_confirm": (
            "<b>Крок 6/6. Перевірте заявку перед відправкою:</b>\n\n"
            "• <b>Завдання:</b> {task_type}\n"
            "• <b>Кількість каналів:</b> {channels}\n"
            "• <b>Пріоритет на демо:</b> {features}\n"
            "• <b>Коментар:</b> {description}\n"
            "• <b>Контакт:</b> {contact}\n\n"
            "Надсилаємо заявку?"
        ),
        "brief_submit_btn": "✅ Надіслати заявку",
        "brief_cancel_btn": "❌ Скасувати",
        "brief_cancelled": "Заявку скасовано. Ви повернулися в головне меню.",
        "brief_submitted": (
            "✅ <b>Заявку #{lead_id} прийнято!</b>\n\n"
            "Команда <b>Pulsar Air (Galaxy Solutions)</b> уже отримала ваш бриф і "
            "зв’яжеться з вами протягом 1 робочого дня (зазвичай за 1–2 години), щоб узгодити 20-хвилинне демо."
        ),
        "brief_expect_button": "Будь ласка, оберіть варіант за допомогою кнопок вище або скасуйте бриф.",
        # Quick Ask (2 steps)
        "ask_step1_prompt": (
            "<b>💬 Швидке питання команді Pulsar Air</b>\n\n"
            "Напишіть ваше запитання (технічні вимоги, формати, тестовий потік чи ціна) одним повідомленням:"
        ),
        "ask_step2_contact": (
            "<b>Крок 2/2.</b> Куди відповісти? Оберіть Telegram, поділіться номером або введіть email/телефон "
            "(відповімо протягом 1 робочого дня):"
        ),
        "ask_task_label": "💬 Швидке питання",
        "ask_submitted": (
            "✅ <b>Питання #{lead_id} отримано!</b>\n\n"
            "Команда <b>Pulsar Air (Galaxy Solutions)</b> відповість вам протягом 1 робочого дня."
        ),
    },
    "en": {
        # Language & Welcome
        "choose_lang_prompt": (
            "<b>Pulsar Air</b> (Galaxy Solutions) — керований 24/7 плейаут у дата-центрі від 500 EUR/міс.\n"
            "Managed 24/7 data-center playout from 500 EUR/mo.\n\n"
            "🌐 Оберіть мову / Choose your language:"
        ),
        "lang_saved": "✅ Language saved: <b>English</b>.",
        "welcome_text": (
            "<b>Pulsar Air</b> by <b>Galaxy Solutions</b> — managed 24/7 playout in a data center "
            "controlled from your browser.\n\n"
            "Launch and scale <b>FAST</b> and thematic TV channels with zero server CapEx, "
            "upfront software licenses, or in-house infra ops:\n"
            "• <b>from 500 EUR/mo</b> per channel for 3+ channel networks (or <b>700 EUR/mo</b> for 1 turnkey channel)\n"
            "• <b>PulsarHTML 2D/3D graphics</b> &amp; <b>MoonIngest</b> already included\n"
            "• <b>GPU servers (NVIDIA RTX 4000)</b>, <b>99.5% SLA</b> &amp; risk-free launch in <b>2 days</b> "
            "with zero downtime\n\n"
            "Choose a section below or book a 20-minute live demo."
        ),
        "menu_hint": "Choose a section from the menu below 👇",
        "unknown_text": (
            "I didn't recognize that message. Please use the menu below, tap <b>«📅 Book a Demo»</b> for an estimate, "
            "or <b>«💬 Ask a Question»</b> for a quick reply."
        ),
        # Main Menu ReplyKeyboard buttons
        "btn_demo": "📅 Book a Demo",
        "btn_pricing": "💰 Pricing & Economics",
        "btn_how": "⚙️ How It Works",
        "btn_case": "📺 Case & Migration",
        "btn_pdf": "📄 PDF Deck",
        "btn_ask": "💬 Ask a Question",
        "btn_lang": "🌐 Language / Мова",
        # Info sections + PDF + CTA
        "pricing_text": (
            "<b>💰 Pulsar Air Pricing &amp; Economics</b>\n\n"
            "<b>1. Turnkey Channel — 700 EUR / mo</b>\n"
            "• 24/7 Playout, MAM &amp; browser scheduling\n"
            "• MoonIngest &amp; transcoding (NVIDIA NVENC)\n"
            "• <b>1,000 hours</b> of content storage\n"
            "• 1 <b>PulsarHTML</b> 2D/3D graphics license\n"
            "• 24/7 dedicated GPU infrastructure, tech support, <b>99.5% SLA</b>\n\n"
            "<b>2. Network of 3+ channels — from 500 EUR / mo per channel</b>\n"
            "• Everything in Turnkey + centralized multi-channel management\n\n"
            "<b>📉 Proven ROI &amp; Savings</b>\n"
            "• Against a 1,000 EUR/channel budget on the 3+ channel network tier (500 EUR/mo) — save "
            "<b>up to 6,000 EUR/yr</b> per channel (<b>up to 18,000 EUR/yr</b> for a 3-channel network).\n"
            "• Against cloud setups like <i>Veset Nimbus Standard</i> "
            "(from $999/mo + AWS ~$800–1,100/mo billed separately) — save <b>11,000+ EUR/yr</b> even on a single channel, "
            "with <b>PulsarHTML 2D/3D graphics</b> &amp; <b>MoonIngest</b> already included "
            "(unlike stripped-down FAST builders).\n\n"
            "<b>➕ Add-ons</b>\n"
            "• <b>Engineering Support (200 EUR / mo)</b> — dedicated engineer &amp; template assistance\n"
            "• Extra <b>PulsarHTML seat — 35 EUR / mo</b>\n"
            "• <b>1+1 hot redundancy — on request</b>\n\n"
            "<i>Delivery: SRT (primary &amp; backup), RTMP, HLS to OTT platforms and headends. "
            "CDN functions are not included.</i>\n\n"
            "Get an exact estimate for your channel count in 1 minute 👇"
        ),
        "how_it_works_text": (
            "<b>⚙️ How Pulsar Air Works (4 Browser Steps)</b>\n\n"
            "<b>1. Upload + MoonIngest</b>\n"
            "SFTP or Watch Folder: automated codec &amp; audio QA, batch loudness, and "
            "<b>NVIDIA NVENC</b> transcoding (Full HD (e.g. 1080p25/50/60)) — included in your plan.\n\n"
            "<b>2. Error-Free Scheduling</b>\n"
            "Frame-accurate <b>Mark In/Out</b> without re-encoding, weekly calendar with gap alerts, and "
            "<b>XMLTV / CSV</b> EPG export.\n\n"
            "<b>3. 2D/3D Graphics (PulsarHTML)</b>\n"
            "WebGL &amp; schedule-driven promos with locked layouts — operators update copy safely without "
            "breaking design.\n\n"
            "<b>4. 24/7 Playout</b>\n"
            "Safe <b>Cue → Take</b> transitions only on <b>READY</b> status, persistent logo layers, "
            "role access, and SRT, RTMP, HLS outputs.\n\n"
            "<b>🖥 Infrastructure &amp; 99.5% SLA</b>\n"
            "Dedicated <b>NVIDIA RTX 4000</b> server, isolated VM, 24/7 monitoring, and round-the-clock "
            "24/7 incident recovery. You run schedules &amp; content — we run the data center.\n\n"
            "<b>🗺 Roadmap</b>\n"
            "• <b>Now:</b> 24/7 VOD channels\n"
            "• <b>Next:</b> <b>SCTE-35</b> / SSAI\n"
            "• <b>Later:</b> <b>Live Input</b> (studio/event switching)"
        ),
        "case_text": (
            "<b>📺 Case Study &amp; Risk-Free Migration</b>\n\n"
            "<b>Production NDA Case:</b>\n"
            "• <b>5 Full HD channels 24/7 on 1 GPU server</b>\n"
            "• Individual schedule, 2D/3D graphics &amp; logos per channel\n"
            "• <b>SRT</b> delivery\n"
            "• <b>Business result:</b> a compact operator shift runs all channels from one window — "
            "no separate infra engineer per channel\n\n"
            "<b>🔄 Zero-Downtime Migration — Launch in 2 Days</b>\n"
            "1. We validate your sample files and stream specs\n"
            "2. We ingest your starter content pack via SFTP\n"
            "3. We spin up a parallel test stream and verify it together\n"
            "4. We switch distribution over to Pulsar Air with zero downtime\n\n"
            "<i>Your current broadcast keeps running uninterrupted until the new stream is fully signed off.</i>"
        ),
        "cta_book_demo": "📅 Book a 20-min Demo",
        "cta_calc_pricing": "🧮 Estimate for My Channels",
        "cta_request_test": "🧪 Request Parallel Test Stream",
        "cta_quick_ask": "💬 Ask a Quick Question",
        "cta_get_pdf": "📄 Get PDF Deck",
        "cta_show_case": "📺 2-Day Migration Plan",
        "pdf_caption": (
            "📄 <b>Pulsar Air Deck (Galaxy Solutions)</b> — pricing &amp; ROI, architecture, "
            "production case study, and 2-day launch plan.\n\n"
            "Ready to discuss your channels? Pick an action below 👇"
        ),
        "pdf_missing": (
            "📄 The PDF deck is currently being updated. Book a demo right here in the bot, "
            "and we will send you the latest deck along with a tailored estimate."
        ),
        # Lead Brief (6 steps)
        "brief_intro": (
            "<b>📅 Book a 20-Minute Demo &amp; Estimate</b>\n"
            "This takes under a minute (6 quick steps)."
        ),
        "brief_step1_task": "<b>Step 1/6.</b> What is your primary goal?",
        "brief_task_new_fast": "🚀 Launch a new FAST / TV channel",
        "brief_task_migration": "🔄 Migrate an existing channel",
        "brief_task_consult": "💬 Consultation & cost estimate",
        "brief_step2_channels": "<b>Step 2/6.</b> How many channels are you planning to launch or migrate?",
        "brief_ch_1": "1",
        "brief_ch_2": "2",
        "brief_ch_3_5": "3–5",
        "brief_ch_6_plus": "6+",
        "brief_step3_features": (
            "<b>Step 3/6.</b> What should we focus on during the demo?\n"
            "<i>Core playout, MoonIngest &amp; PulsarHTML are already included. Toggle items or tap "
            "«Standard Turnkey».</i>"
        ),
        "brief_feat_playout": "📺 Playout (Core & Broadcast Schedule)",
        "brief_feat_graphics": "🎨 PulsarHTML Graphics (2D/3D)",
        "brief_feat_ingest": "📥 MoonIngest + Transcoding",
        "brief_feat_redundancy": "🛡 1+1 Hot Redundancy",
        "brief_feat_managed_ops": "👨‍💻 Engineering Support (200 EUR/mo)",
        "brief_feat_scte35": "📢 SCTE-35 / SSAI (Roadmap)",
        "brief_feat_live": "🎥 Live Input (Roadmap)",
        "brief_feat_done": "✅ Done",
        "brief_feat_none": "None selected",
        "brief_feat_standard_btn": "⚡ Standard Turnkey (Next ➡️)",
        "brief_feat_standard_value": "Standard Turnkey (Playout + MoonIngest + PulsarHTML)",
        "brief_back_btn": "⬅️ Back",
        "brief_step4_desc": (
            "<b>Step 4/6.</b> Briefly describe your current setup, formats, or questions "
            "(send a message or tap «Skip»)."
        ),
        "brief_skip_desc": "⏭ Skip",
        "brief_desc_skipped": "Skipped",
        "brief_step5_contact": (
            "<b>Step 5/6.</b> How should we reach you? Tap the 1-tap Telegram button below (if available), "
            "share your phone, or type your phone, @username, or email (we reply within 1 business day):"
        ),
        "brief_use_tg_btn": "💬 Contact me on Telegram (@{username})",
        "brief_share_phone_btn": "📱 Share Phone Number",
        "brief_contact_empty": "Please enter a valid contact (phone number, @username, or email).",
        "brief_step6_confirm": (
            "<b>Step 6/6. Please review your brief before submitting:</b>\n\n"
            "• <b>Goal:</b> {task_type}\n"
            "• <b>Channels:</b> {channels}\n"
            "• <b>Demo focus:</b> {features}\n"
            "• <b>Notes:</b> {description}\n"
            "• <b>Contact:</b> {contact}\n\n"
            "Submit this request?"
        ),
        "brief_submit_btn": "✅ Submit Request",
        "brief_cancel_btn": "❌ Cancel",
        "brief_cancelled": "Brief cancelled. You are back in the main menu.",
        "brief_submitted": (
            "✅ <b>Request #{lead_id} received!</b>\n\n"
            "The <b>Pulsar Air (Galaxy Solutions)</b> team has received your brief and "
            "will reach out within 1 business day (usually 1–2 hours) to schedule your 20-minute live demo."
        ),
        "brief_expect_button": "Please select an option using the buttons above or cancel the brief.",
        # Quick Ask (2 steps)
        "ask_step1_prompt": (
            "<b>💬 Quick Question for the Pulsar Air Team</b>\n\n"
            "Send your question (tech specs, formats, test stream, or pricing) in one message:"
        ),
        "ask_step2_contact": (
            "<b>Step 2/2.</b> Where should we reply? Choose Telegram, share your phone number, or enter "
            "your email/phone (we reply within 1 business day):"
        ),
        "ask_task_label": "💬 Quick Question",
        "ask_submitted": (
            "✅ <b>Question #{lead_id} received!</b>\n\n"
            "The <b>Pulsar Air (Galaxy Solutions)</b> team will reply to you within 1 business day."
        ),
    },
    # Russian locale is temporarily disabled (kept commented for future re-enable).
    # "ru": {
    #     # Language & Welcome
    #     "choose_lang_prompt": (
    #         "🌐 Выберите язык интерфейса / Оберіть мову / Choose your language:"
    #     ),
    #     "lang_saved": "✅ Язык сохранён: <b>Русский</b>.",
    #     "welcome_text": (
    #         "<b>Pulsar Air</b> — управляемый вещательный комплекс 24/7 в дата-центре с работой из браузера.\n\n"
    #         "Решение для <b>FAST</b> и тематических телеканалов без покупки серверов, лицензий "
    #         "и содержания собственной инженерной команды:\n"
    #         "• <b>700 EUR/мес</b> за канал «под ключ» (от <b>500 EUR/мес</b> в сети от 3 каналов)\n"
    #         "• Вещание 24/7 на выделенном GPU-сервере с <b>SLA 99.5%</b>\n"
    #         "• Безопасная миграция и запуск за <b>2 дня</b> после получения стартового пакета\n\n"
    #         "Выберите раздел в меню ниже или закажите 20-минутное демо."
    #     ),
    #     "menu_hint": "Выберите нужный раздел в меню ниже 👇",
    #     "unknown_text": (
    #         "Не распознал сообщение. Воспользуйтесь кнопками меню ниже или нажмите "
    #         "<b>«📅 Заказать демо»</b>, чтобы оставить заявку."
    #     ),
    #     # Main Menu ReplyKeyboard buttons
    #     "btn_demo": "📅 Заказать демо",
    #     "btn_pricing": "💰 Тарифы и экономия",
    #     "btn_how": "⚙️ Как это работает",
    #     "btn_case": "📺 Кейс и миграция",
    #     "btn_pdf": "📄 PDF-презентация",
    #     "btn_contacts": "📞 Контакты",
    #     "btn_lang": "🌐 Язык / Language",
    #     # Info sections + PDF + CTA
    #     "pricing_text": (
    #         "<b>💰 Тарифы Pulsar Air и экономия</b>\n\n"
    #         "<b>1. Канал «Под ключ» — 700 EUR / мес</b>\n"
    #         "• Playout 24/7, MAM и браузерное планирование\n"
    #         "• MoonIngest и транскодирование (NVIDIA NVENC)\n"
    #         "• <b>1 000 часов</b> хранилища контента\n"
    #         "• 1 лицензия графики <b>PulsarHTML</b>\n"
    #         "• Выделенная GPU-инфраструктура 24/7, техподдержка, <b>SLA 99.5%</b>\n\n"
    #         "<b>2. Сеть 3+ каналов — от 500 EUR / мес за канал</b>\n"
    #         "• Всё из тарифа «Под ключ» + централизованное управление сетью каналов\n\n"
    #         "<b>📉 Экономия до 50%</b>\n"
    #         "• При бюджете ~1 000 EUR/канал или по сравнению с <i>Veset Nimbus Standard</i> "
    #         "(от $999/мес + AWS оплачивается отдельно) экономия составляет <b>до 6 000 EUR/год</b> на канале "
    #         "или <b>до 18 000 EUR/год</b> для сети из 3 каналов.\n"
    #         "• Для справки: упрощённый <i>Veset FAST</i> (без live-графики) стартует от $499/мес "
    #         "(проверено 30.12.2026).\n\n"
    #         "<b>➕ Дополнительные опции</b>\n"
    #         "• <b>Managed Ops (+200 EUR / мес)</b> — выделенный инженер и помощь с шаблонами\n"
    #         "• Дополнительное место <b>PulsarHTML — 35 EUR / мес</b>\n"
    #         "• Горячее резервирование <b>1+1 — по запросу</b>\n\n"
    #         "<i>Доставка: SRT (primary &amp; backup), RTMP, HLS на OTT-платформы и головные станции. "
    #         "Функции CDN не включены.</i>"
    #     ),
    #     "how_it_works_text": (
    #         "<b>⚙️ Как работает Pulsar Air (4 шага в браузере)</b>\n\n"
    #         "<b>1. Загрузка + MoonIngest</b>\n"
    #         "• Загрузка через <b>SFTP</b> или <b>Watch Folder</b>\n"
    #         "• Автопроверка формата, разрешения, FPS, кодека, аудиодорожек и языков\n"
    #         "• Транскодирование <b>NVIDIA NVENC</b> (напр. FullHD 1080p25) и пакетный анализ громкости — "
    #         "уже включены в тариф\n\n"
    #         "<b>2. Планирование эфира</b>\n"
    #         "• Разметка <b>Mark In/Out</b> и создание субклипов без перекодирования\n"
    #         "• Недельный календарь с миниатюрами и контролем пустых слотов\n"
    #         "• Экспорт EPG в форматах <b>XMLTV</b> и <b>CSV</b>\n\n"
    #         "<b>3. 2D/3D-графика PulsarHTML</b>\n"
    #         "• WebGL, таймлайн и кривые Безье\n"
    #         "• Автоматические промо по расписанию (название, время, возрастной рейтинг)\n"
    #         "• Защищённые редактируемые поля — операторы не сломают вёрстку\n\n"
    #         "<b>4. Playout 24/7</b>\n"
    #         "• Безопасный переход <b>Cue → Take</b> только после статуса <b>READY</b>\n"
    #         "• Сквозные слои логотипа и фона через переходы\n"
    #         "• Роли: редактор / оператор / администратор; выходы SRT, RTMP, HLS\n\n"
    #         "<b>🖥 Инфраструктура и ответственность</b>\n"
    #         "• Выделенный сервер с <b>NVIDIA RTX 4000</b>, изолированная VM, мониторинг 24/7, "
    #         "ночное восстановление при сбоях инфраструктуры, <b>SLA 99.5%</b>.\n"
    #         "• <i>Клиент:</i> расписание, управление эфиром, библиотека контента. "
    #         "<i>Мы:</i> ДЦ-инфраструктура, мониторинг 24/7, восстановление после инцидентов, поддержка и развитие платформы.\n\n"
    #         "<b>🗺 Дорожная карта</b>\n"
    #         "• <b>Доступно сейчас:</b> 24/7 VOD-каналы\n"
    #         "• <b>Следующий релиз:</b> <b>SCTE-35</b> и автоматизация рекламы SSAI\n"
    #         "• <b>Далее:</b> <b>Live Input</b> (переключение на студийные/событийные трансляции)"
    #     ),
    #     "case_text": (
    #         "<b>📺 Кейс (NDA) и безопасная миграция</b>\n\n"
    #         "<b>Боевой кейс под NDA:</b>\n"
    #         "• <b>5 Full HD каналов 24/7 на 1 GPU-сервере</b> (CasparCG 1–5)\n"
    #         "• Индивидуальное расписание, графика и логотипы для каждого канала\n"
    #         "• Доставка по <b>SRT</b>, компактная команда операторов, управление из одного окна\n\n"
    #         "<b>🔄 Миграция без риска — запуск за 2 дня</b>\n"
    #         "1. Проверяем тестовые файлы\n"
    #         "2. Получаем стартовый пакет контента по SFTP\n"
    #         "3. Поднимаем параллельный тестовый поток\n"
    #         "4. Переключаем дистрибуцию на Pulsar Air\n\n"
    #         "<i>Старое вещание продолжает работать, пока новый поток полностью не проверен.</i>"
    #     ),
    #     "contacts_text": (
    #         "<b>📞 Контакты Pulsar Air</b>\n\n"
    #         "Покажем платформу вживую на <b>20-минутном демо</b>: "
    #         "разберём вашу схему каналов, форматы и план миграции.\n\n"
    #         "• Контакт: <b>{contact_name}</b>\n"
    #         "• Телефон: <code>{contact_phone}</code>\n"
    #         "• Email: <code>{contact_email}</code>\n\n"
    #         "Или нажмите кнопку ниже, чтобы заполнить короткий бриф прямо в боте."
    #     ),
    #     "cta_book_demo": "📅 Заказать 20-мин демо",
    #     "pdf_caption": "📄 Презентация Pulsar Air — архитектура, тарифы, кейс и план миграции.",
    #     "pdf_missing": (
    #         "📄 PDF-презентация временно обновляется. Оставьте заявку на демо или "
    #         "свяжитесь с нами в разделе «Контакты», и мы отправим актуальный файл напрямую."
    #     ),
    #     # Lead Brief (6 steps)
    #     "brief_intro": (
    #         "<b>📅 Заказ 20-минутного демо и расчёт</b>\n"
    #         "Это займёт меньше минуты (6 коротких шагов)."
    #     ),
    #     "brief_step1_task": "<b>Шаг 1/6.</b> Какая задача сейчас в приоритете?",
    #     "brief_task_new_fast": "🚀 Запуск нового FAST/ТВ-канала",
    #     "brief_task_migration": "🔄 Миграция текущего канала",
    #     "brief_task_multi": "📡 Сеть из нескольких каналов (3+)",
    #     "brief_task_consult": "💬 Консультация и расчёт",
    #     "brief_step2_channels": "<b>Шаг 2/6.</b> Сколько каналов планируете?",
    #     "brief_ch_1": "1",
    #     "brief_ch_2": "2",
    #     "brief_ch_3_5": "3–5",
    #     "brief_ch_6_plus": "6+",
    #     "brief_step3_features": (
    #         "<b>Шаг 3/6.</b> Какие опции важны? (Выберите одну или несколько, затем нажмите «Готово»)"
    #     ),
    #     "brief_feat_playout": "📺 Плейаут (ядро и эфирная сетка)",
    #     "brief_feat_graphics": "🎨 Графика PulsarHTML",
    #     "brief_feat_ingest": "📥 MoonIngest + транскодирование",
    #     "brief_feat_redundancy": "🛡 Резервирование 1+1",
    #     "brief_feat_managed_ops": "👨‍💻 Managed Ops (+200 EUR/мес)",
    #     "brief_feat_scte35": "📢 SCTE-35 / SSAI (Roadmap)",
    #     "brief_feat_live": "🎥 Live Input (Roadmap)",
    #     "brief_feat_done": "✅ Готово",
    #     "brief_feat_none": "Не выбрано",
    #     "brief_step4_desc": (
    #         "<b>Шаг 4/6.</b> Кратко опишите текущий сетап, форматы или вопросы "
    #         "(отправьте текстом или нажмите «Пропустить»)."
    #     ),
    #     "brief_skip_desc": "⏭ Пропустить",
    #     "brief_desc_skipped": "Пропущено",
    #     "brief_step5_contact": (
    #         "<b>Шаг 5/6.</b> Оставьте контакт для связи (телефон, Telegram @username или email) "
    #         "или нажмите кнопку ниже, чтобы поделиться номером."
    #     ),
    #     "brief_share_phone_btn": "📱 Поделиться номером",
    #     "brief_contact_empty": "Пожалуйста, укажите корректный контакт (номер, @username или email).",
    #     "brief_step6_confirm": (
    #         "<b>Шаг 6/6. Проверьте заявку перед отправкой:</b>\n\n"
    #         "• <b>Задача:</b> {task_type}\n"
    #         "• <b>Каналы:</b> {channels}\n"
    #         "• <b>Опции:</b> {features}\n"
    #         "• <b>Комментарий:</b> {description}\n"
    #         "• <b>Контакт:</b> {contact}\n\n"
    #         "Отправляем заявку?"
    #     ),
    #     "brief_submit_btn": "✅ Отправить заявку",
    #     "brief_cancel_btn": "❌ Отмена",
    #     "brief_cancelled": "Заявка отменена. Вы вернулись в главное меню.",
    #     "brief_submitted": (
    #         "✅ <b>Заявка #{lead_id} принята!</b>\n\n"
    #         "Мы свяжемся с вами в ближайшее время, чтобы согласовать 20-минутное демо.\n"
    #         "По срочным вопросам: <b>{contact_name}</b>, <code>{contact_phone}</code>."
    #     ),
    #     "brief_expect_button": "Пожалуйста, выберите вариант с помощью кнопок выше или отмените бриф.",
    # },
}


def normalize_lang(lang: str | None) -> str:
    """Return a supported language code or DEFAULT_LANG."""
    if not lang or not isinstance(lang, str):
        return DEFAULT_LANG
    code = lang.strip().lower().split("-")[0].split("_")[0]
    if code == "ua":
        code = "uk"
    if code in SUPPORTED_LANGS:
        return code
    return DEFAULT_LANG


def t(lang: str | None, key: str, **kwargs: Any) -> str:
    """Look up a localized string with fallback to DEFAULT_LANG and optional formatting."""
    norm = normalize_lang(lang)
    lang_strings = STRINGS.get(norm, STRINGS[DEFAULT_LANG])
    text = lang_strings[key] if key in lang_strings else STRINGS[DEFAULT_LANG][key]
    if kwargs:
        return text.format(**kwargs)
    return text


def all_button_texts(key: str) -> set[str]:
    """Return the set of localized button texts across all supported languages."""
    return {STRINGS[lang][key] for lang in SUPPORTED_LANGS}


def lang_display_name(lang: str) -> str:
    """Return the human-readable display label for a language code."""
    return _LANG_DISPLAY_NAMES[normalize_lang(lang)]
