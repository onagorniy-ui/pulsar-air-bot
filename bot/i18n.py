"""Internationalization strings and helpers for the Pulsar Air Telegram bot."""

from __future__ import annotations

from typing import Any

SUPPORTED_LANGS: tuple[str, ...] = ("uk", "en")  # , "ru"
DEFAULT_LANG: str = "uk"

TASK_TYPE_KEYS: tuple[str, ...] = ("new_fast", "migration", "multi", "consult")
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
            "🌐 Оберіть мову інтерфейсу / Choose your language:"
        ),
        "lang_saved": "✅ Мову збережено: <b>Українська</b>.",
        "welcome_text": (
            "<b>Pulsar Air</b> — керований мовний комплекс 24/7 у дата-центрі з керуванням у браузері.\n\n"
            "Рішення для <b>FAST</b> і тематичних телеканалів без купівлі серверів, ліцензій "
            "та утримання власної інженерної команди:\n"
            "• <b>від 550 EUR/міс</b> у мережі від 3 каналів (або <b>700 EUR/міс</b> за 1 канал «під ключ»)\n"
            "• Мовлення 24/7 на <b>GPU серверах</b> з <b>SLA 99.5%</b>\n"
            "• Ризик-фрі міграція та запуск за <b>2 дні</b> після стартового пакета\n\n"
            "Оберіть розділ у меню нижче або замовте 20-хвилинне демо."
        ),
        "menu_hint": "Оберіть потрібний розділ у меню нижче 👇",
        "unknown_text": (
            "Не розпізнав запит. Скористайтеся кнопками меню нижче або натисніть "
            "<b>«📅 Замовити демо»</b>, щоб залишити бриф."
        ),
        # Main Menu ReplyKeyboard buttons
        "btn_demo": "📅 Замовити демо",
        "btn_pricing": "💰 Тарифи і економіка",
        "btn_how": "⚙️ Як це працює",
        "btn_case": "📺 Кейс і міграція",
        "btn_pdf": "📄 PDF-презентація",
        "btn_contacts": "📞 Контакти",
        "btn_lang": "🌐 Мова / Language",
        # Info sections + PDF + CTA
        "pricing_text": (
            "<b>💰 Тарифи і економіка Pulsar Air</b>\n\n"
            "<b>1. Канал «Під ключ» — 700 EUR / міс</b>\n"
            "• Playout 24/7, MAM та браузерне планування\n"
            "• MoonIngest і транскодування (NVIDIA NVENC)\n"
            "• <b>1 000 годин</b> сховища контенту\n"
            "• 1 ліцензія графіки <b>PulsarHTML</b>\n"
            "• Виділена 24/7 GPU-інфраструктура, техпідтримка, <b>SLA 99.5%</b>\n\n"
            "<b>2. Мережа 3+ каналів — від 550 EUR / міс за канал</b>\n"
            "• Усе зі стандарту «Під ключ» + централізоване керування мережею каналів\n\n"
            "<b>📉 Економія до 50%</b>\n"
            "• При бюджеті ~1 000 EUR/канал або порівняно з <i>Veset Nimbus Standard</i> "
            "(від $999/міс + AWS ~$800–1 100/міс окремо) економія сягає <b>до 5 400 EUR/рік</b> на 1 каналі "
            "або <b>до 16 200 EUR/рік</b> для мережі з 3 каналів.\n"
            "• Для довідки: спрощений <i>Veset FAST</i> (без live-графіки) стартує від $499/міс "
            "(перевірено 30.12.2026).\n\n"
            "<b>➕ Додаткові опції</b>\n"
            "• <b>Інженерна підтримка (200 EUR / міс)</b> — виділений інженер і допомога з шаблонами\n"
            "• Додаткове робоче місце <b>PulsarHTML — 35 EUR / міс</b>\n"
            "• Гаряче резервування <b>1+1 — за запитом</b>\n\n"
            "<i>Доставка: SRT (primary &amp; backup), RTMP, HLS на OTT-платформи та головні станції. "
            "Функції CDN не входять у тариф.</i>"
        ),
        "how_it_works_text": (
            "<b>⚙️ Як працює Pulsar Air (4 кроки в браузері)</b>\n\n"
            "<b>1. Завантаження + MoonIngest</b>\n"
            "• Завантаження через <b>SFTP</b> або <b>Watch Folder</b>\n"
            "• Автоматична перевірка формату, роздільності, FPS, кодека, аудіодоріжок і мов\n"
            "• Транскодування <b>NVIDIA NVENC</b> (напр. FullHD 1080p25) та пакетний аналіз гучності — "
            "уже включено в тариф\n\n"
            "<b>2. Планування ефіру</b>\n"
            "• Розмітка <b>Mark In/Out</b> і створення субкліпів без перекодування\n"
            "• Тижневий календар із мініатюрами та контролем порожніх слотів\n"
            "• Експорт EPG у форматах <b>XMLTV</b> і <b>CSV</b>\n\n"
            "<b>3. 2D/3D-графіка PulsarHTML</b>\n"
            "• WebGL, таймлайн і криві Безьє для ефірної графіки\n"
            "• Промо за розкладом (автопідтягування назви, часу, вікового рейтингу)\n"
            "• Захищені редаговані поля — оператори не зламають верстку\n\n"
            "<b>4. Playout 24/7</b>\n"
            "• Безпечний перехід <b>Cue → Take</b> лише після статусу <b>READY</b>\n"
            "• Наскрізні шари логотипа та фону між переходами\n"
            "• Ролі доступу: редактор / оператор / адміністратор; виходи SRT, RTMP, HLS\n\n"
            "<b>🖥 Інфраструктура та відповідальність</b>\n"
            "• Виділений сервер з <b>NVIDIA RTX 4000</b>, ізольована VM, моніторинг 24/7, "
            "нічне відновлення інфраструктурних інцидентів, <b>SLA 99.5%</b>.\n"
            "• <i>Клієнт:</i> розклад, керування ефіром, бібліотека контенту. "
            "<i>Ми:</i> ДЦ-інфраструктура, моніторинг 24/7, відновлення після збоїв, підтримка та розвиток платформи.\n\n"
            "<b>🗺 Дорожня карта</b>\n"
            "• <b>Зараз доступно:</b> 24/7 VOD-канали\n"
            "• <b>Наступний реліз:</b> <b>SCTE-35</b> та автоматизація реклами SSAI\n"
            "• <b>Далі:</b> <b>Live Input</b> (перемикання на студійні/подієві трансляції)"
        ),
        "case_text": (
            "<b>📺 Кейс (NDA) та безризикова міграція</b>\n\n"
            "<b>Бойовий кейс під NDA:</b>\n"
            "• <b>5 Full HD каналів 24/7 на 1 GPU-сервері</b>\n"
            "• Індивідуальний розклад, графіка та логотипи для кожного каналу\n"
            "• Доставка по <b>SRT</b>, компактна команда операторів, керування з одного вікна\n\n"
            "<b>🔄 Міграція без ризику — запуск за 2 дні</b>\n"
            "1. Перевіряємо ваші тестові файли та вимоги до потоку\n"
            "2. Отримуємо стартовий пакет контенту по SFTP\n"
            "3. Піднімаємо паралельний тестовий потік і перевіряємо його разом\n"
            "4. Перемикаємо дистрибуцію на Pulsar Air\n\n"
            "<i>Ваше поточне мовлення продовжує працювати, доки новий потік не буде повністю перевірено.</i>"
        ),
        "contacts_text": (
            "<b>📞 Контакти Pulsar Air</b>\n\n"
            "Готові показати платформу наживо на <b>20-хвилинному демо</b>: "
            "розберемо вашу схему каналів, формати та план міграції.\n\n"
            "• Контакт: <b>{contact_name}</b>\n"
            "• Телефон: <code>{contact_phone}</code>\n"
            "• Email: <code>{contact_email}</code>\n\n"
            "Або натисніть кнопку нижче, щоб заповнити короткий бриф прямо в боті."
        ),
        "cta_book_demo": "📅 Замовити 20-хв демо",
        "pdf_caption": "📄 Презентація Pulsar Air — архітектура, тарифи, кейс і план міграції.",
        "pdf_missing": (
            "📄 PDF-презентація тимчасово оновлюється. Залиште заявку на демо або "
            "зв'яжіться з нами у розділі «Контакти», і ми надішлемо актуальний файл напряму."
        ),
        # Lead Brief (6 steps)
        "brief_intro": (
            "<b>📅 Замовлення 20-хвилинного демо та прорахунок</b>\n"
            "Це займе до 1 хвилини (6 коротких кроків)."
        ),
        "brief_step1_task": "<b>Крок 1/6.</b> Яке завдання зараз у пріоритеті?",
        "brief_task_new_fast": "🚀 Запуск нового FAST/ТВ-каналу",
        "brief_task_migration": "🔄 Міграція поточного каналу",
        "brief_task_multi": "📡 Мережа з кількох каналів (3+)",
        "brief_task_consult": "💬 Консультація та прорахунок",
        "brief_step2_channels": "<b>Крок 2/6.</b> Скільки каналів плануєте запускати або переносити?",
        "brief_ch_1": "1",
        "brief_ch_2": "2",
        "brief_ch_3_5": "3–5",
        "brief_ch_6_plus": "6+",
        "brief_step3_features": (
            "<b>Крок 3/6.</b> Які опції вам важливі? (Оберіть одну або кілька, потім натисніть «Готово»)"
        ),
        "brief_feat_playout": "📺 Плейаут (ядро та ефірна сітка)",
        "brief_feat_graphics": "🎨 Графіка PulsarHTML",
        "brief_feat_ingest": "📥 MoonIngest + транскодування",
        "brief_feat_redundancy": "🛡 Резервування 1+1",
        "brief_feat_managed_ops": "👨‍💻 Інженерна підтримка (200 EUR/міс)",
        "brief_feat_scte35": "📢 SCTE-35 / SSAI (Roadmap)",
        "brief_feat_live": "🎥 Live Input (Roadmap)",
        "brief_feat_done": "✅ Готово",
        "brief_feat_none": "Не вказано",
        "brief_step4_desc": (
            "<b>Крок 4/6.</b> Коротко опишіть поточний сетап, формати або побажання "
            "(надішліть текстом або натисніть «Пропустити»)."
        ),
        "brief_skip_desc": "⏭ Пропустити",
        "brief_desc_skipped": "Пропущено",
        "brief_step5_contact": (
            "<b>Крок 5/6.</b> Залиште контакт для зв'язку (телефон, Telegram @username або email), "
            "або скористайтеся кнопкою нижче, щоб поділитися номером."
        ),
        "brief_share_phone_btn": "📱 Поділитися номером",
        "brief_contact_empty": "Будь ласка, вкажіть коректний контакт (номер, @username або email).",
        "brief_step6_confirm": (
            "<b>Крок 6/6. Перевірте заявку перед відправкою:</b>\n\n"
            "• <b>Завдання:</b> {task_type}\n"
            "• <b>Кількість каналів:</b> {channels}\n"
            "• <b>Опції:</b> {features}\n"
            "• <b>Коментар:</b> {description}\n"
            "• <b>Контакт:</b> {contact}\n\n"
            "Надсилаємо заявку?"
        ),
        "brief_submit_btn": "✅ Надіслати заявку",
        "brief_cancel_btn": "❌ Скасувати",
        "brief_cancelled": "Заявку скасовано. Ви повернулися в головне меню.",
        "brief_submitted": (
            "✅ <b>Заявку #{lead_id} прийнято!</b>\n\n"
            "Ми зв'яжемося з вами найближчим часом для узгодження 20-хвилинного демо.\n"
            "Якщо питання термінове — пишіть або телефонуйте: <b>{contact_name}</b>, "
            "<code>{contact_phone}</code>."
        ),
        "brief_expect_button": "Будь ласка, оберіть варіант за допомогою кнопок вище або скасуйте бриф.",
    },
    "en": {
        # Language & Welcome
        "choose_lang_prompt": (
            "🌐 Оберіть мову інтерфейсу / Choose your language:"
        ),
        "lang_saved": "✅ Language saved: <b>English</b>.",
        "welcome_text": (
            "<b>Pulsar Air</b> — managed 24/7 playout in a data center controlled from your browser.\n\n"
            "Built for <b>FAST</b> and thematic TV channels with no server purchases, upfront licenses, "
            "or in-house infrastructure ops:\n"
            "• <b>from 550 EUR/mo</b> per channel for 3+ channel networks (or <b>700 EUR/mo</b> for 1 turnkey channel)\n"
            "• 24/7 playout on <b>GPU servers</b> with <b>99.5% SLA</b>\n"
            "• Risk-free migration &amp; launch in <b>2 days</b> after receiving the starter pack\n\n"
            "Choose a section below or book a 20-minute live demo."
        ),
        "menu_hint": "Choose a section from the menu below 👇",
        "unknown_text": (
            "I didn't recognize that message. Please use the menu buttons below or tap "
            "<b>«📅 Book a Demo»</b> to submit a brief."
        ),
        # Main Menu ReplyKeyboard buttons
        "btn_demo": "📅 Book a Demo",
        "btn_pricing": "💰 Pricing & Economics",
        "btn_how": "⚙️ How It Works",
        "btn_case": "📺 Case & Migration",
        "btn_pdf": "📄 PDF Deck",
        "btn_contacts": "📞 Contacts",
        "btn_lang": "🌐 Language / Мова",
        # Info sections + PDF + CTA
        "pricing_text": (
            "<b>💰 Pulsar Air Pricing &amp; Economics</b>\n\n"
            "<b>1. Turnkey Channel — 700 EUR / mo</b>\n"
            "• 24/7 Playout, MAM &amp; browser scheduling\n"
            "• MoonIngest &amp; transcoding (NVIDIA NVENC)\n"
            "• <b>1,000 hours</b> of content storage\n"
            "• 1 <b>PulsarHTML</b> graphics license\n"
            "• 24/7 dedicated GPU infrastructure, tech support, <b>99.5% SLA</b>\n\n"
            "<b>2. Network of 3+ channels — from 550 EUR / mo per channel</b>\n"
            "• Everything in Turnkey + centralized multi-channel management\n\n"
            "<b>📉 Up to 50% Savings</b>\n"
            "• Compared to a 1,000 EUR/channel budget or <i>Veset Nimbus Standard</i> "
            "(from $999/mo + AWS ~$800–1,100/mo billed separately) — save <b>up to 5,400 EUR/yr</b> per channel, "
            "or <b>up to 16,200 EUR/yr</b> for a 3-channel network.\n"
            "• Note: simpler <i>Veset FAST</i> (without live graphics) starts from $499/mo "
            "(checked 30.12.2026).\n\n"
            "<b>➕ Add-ons</b>\n"
            "• <b>Engineering Support (200 EUR / mo)</b> — dedicated engineer &amp; template assistance\n"
            "• Extra <b>PulsarHTML seat — 35 EUR / mo</b>\n"
            "• <b>1+1 hot redundancy — on request</b>\n\n"
            "<i>Delivery: SRT (primary &amp; backup), RTMP, HLS to OTT platforms and headends. "
            "CDN functions are not included.</i>"
        ),
        "how_it_works_text": (
            "<b>⚙️ How Pulsar Air Works (4 Browser Steps)</b>\n\n"
            "<b>1. Upload + MoonIngest</b>\n"
            "• Upload via <b>SFTP</b> or <b>Watch Folder</b>\n"
            "• Automated check of format, resolution, FPS, codec, audio tracks &amp; languages\n"
            "• <b>NVIDIA NVENC</b> transcoding (e.g. FullHD 1080p25) &amp; batch loudness analysis — "
            "included in your plan\n\n"
            "<b>2. Browser Scheduling</b>\n"
            "• <b>Mark In/Out</b> &amp; sub-clips without re-encoding\n"
            "• Weekly calendar with thumbnails &amp; schedule gap visibility\n"
            "• <b>XMLTV / CSV</b> EPG export\n\n"
            "<b>3. 2D/3D Graphics (PulsarHTML)</b>\n"
            "• WebGL, timeline &amp; Bézier curves\n"
            "• Schedule-driven promos pulling title, air time &amp; rating automatically\n"
            "• Safe editable fields so operators cannot break layouts\n\n"
            "<b>4. 24/7 Playout</b>\n"
            "• Safe <b>Cue → Take</b> transition only after <b>READY</b> status\n"
            "• Persistent logo &amp; background layers across transitions\n"
            "• Editor / operator / admin roles; SRT, RTMP &amp; HLS outputs\n\n"
            "<b>🖥 Infrastructure &amp; Ownership</b>\n"
            "• Dedicated <b>NVIDIA RTX 4000</b> GPU server, isolated VM, 24/7 monitoring, "
            "overnight infrastructure incident recovery, <b>99.5% SLA</b>.\n"
            "• <i>Client:</i> schedule, playout control, content library. "
            "<i>We handle:</i> DC infrastructure, 24/7 monitoring, incident recovery, support &amp; platform dev.\n\n"
            "<b>🗺 Roadmap</b>\n"
            "• <b>Available now:</b> 24/7 VOD channels\n"
            "• <b>Next release:</b> <b>SCTE-35</b> &amp; SSAI ad automation\n"
            "• <b>Later:</b> <b>Live Input</b> (studio/event live switching)"
        ),
        "case_text": (
            "<b>📺 Case Study (NDA) &amp; Risk-Free Migration</b>\n\n"
            "<b>Production NDA Case:</b>\n"
            "• <b>5 Full HD channels 24/7 on 1 GPU server</b>\n"
            "• Individual schedule, graphics &amp; logos per channel\n"
            "• <b>SRT</b> delivery, small operator team, managed from a single window\n\n"
            "<b>🔄 Risk-Free Migration — Launch in 2 Days</b>\n"
            "1. Sample file validation\n"
            "2. SFTP starter pack upload\n"
            "3. Parallel test stream verification\n"
            "4. Distribution switchover\n\n"
            "<i>Your existing broadcast keeps running until the new stream is fully verified.</i>"
        ),
        "contacts_text": (
            "<b>📞 Pulsar Air Contacts</b>\n\n"
            "Book a <b>20-minute live demo</b> to walk through your channel architecture, "
            "media formats, and migration timeline.\n\n"
            "• Contact: <b>{contact_name}</b>\n"
            "• Phone: <code>{contact_phone}</code>\n"
            "• Email: <code>{contact_email}</code>\n\n"
            "Or tap the button below to submit a quick project brief right here."
        ),
        "cta_book_demo": "📅 Book a 20-min Demo",
        "pdf_caption": "📄 Pulsar Air Presentation — architecture, pricing, case study &amp; migration plan.",
        "pdf_missing": (
            "📄 The PDF deck is currently being updated. Submit a demo brief or reach out via "
            "«Contacts», and we will send you the latest deck directly."
        ),
        # Lead Brief (6 steps)
        "brief_intro": (
            "<b>📅 Book a 20-Minute Demo &amp; Estimate</b>\n"
            "This takes under a minute (6 quick steps)."
        ),
        "brief_step1_task": "<b>Step 1/6.</b> What is your primary goal?",
        "brief_task_new_fast": "🚀 Launch a new FAST / TV channel",
        "brief_task_migration": "🔄 Migrate an existing channel",
        "brief_task_multi": "📡 Multi-channel network (3+)",
        "brief_task_consult": "💬 Consultation & cost estimate",
        "brief_step2_channels": "<b>Step 2/6.</b> How many channels are you planning?",
        "brief_ch_1": "1",
        "brief_ch_2": "2",
        "brief_ch_3_5": "3–5",
        "brief_ch_6_plus": "6+",
        "brief_step3_features": (
            "<b>Step 3/6.</b> Which capabilities matter to you? (Toggle one or more, then tap «Done»)"
        ),
        "brief_feat_playout": "📺 Playout (Core & Broadcast Schedule)",
        "brief_feat_graphics": "🎨 PulsarHTML Graphics",
        "brief_feat_ingest": "📥 MoonIngest + Transcoding",
        "brief_feat_redundancy": "🛡 1+1 Hot Redundancy",
        "brief_feat_managed_ops": "👨‍💻 Engineering Support (200 EUR/mo)",
        "brief_feat_scte35": "📢 SCTE-35 / SSAI (Roadmap)",
        "brief_feat_live": "🎥 Live Input (Roadmap)",
        "brief_feat_done": "✅ Done",
        "brief_feat_none": "None selected",
        "brief_step4_desc": (
            "<b>Step 4/6.</b> Briefly describe your current setup, formats, or questions "
            "(send a message or tap «Skip»)."
        ),
        "brief_skip_desc": "⏭ Skip",
        "brief_desc_skipped": "Skipped",
        "brief_step5_contact": (
            "<b>Step 5/6.</b> Share your contact details (phone, Telegram @username, or email), "
            "or tap the button below to share your phone number."
        ),
        "brief_share_phone_btn": "📱 Share Phone Number",
        "brief_contact_empty": "Please enter a valid contact (phone number, @username, or email).",
        "brief_step6_confirm": (
            "<b>Step 6/6. Please review your brief before submitting:</b>\n\n"
            "• <b>Goal:</b> {task_type}\n"
            "• <b>Channels:</b> {channels}\n"
            "• <b>Options:</b> {features}\n"
            "• <b>Notes:</b> {description}\n"
            "• <b>Contact:</b> {contact}\n\n"
            "Submit this request?"
        ),
        "brief_submit_btn": "✅ Submit Request",
        "brief_cancel_btn": "❌ Cancel",
        "brief_cancelled": "Brief cancelled. You are back in the main menu.",
        "brief_submitted": (
            "✅ <b>Request #{lead_id} received!</b>\n\n"
            "We will reach out shortly to schedule your 20-minute live demo.\n"
            "For urgent inquiries: <b>{contact_name}</b>, <code>{contact_phone}</code>."
        ),
        "brief_expect_button": "Please select an option using the buttons above or cancel the brief.",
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
    #         "• <b>700 EUR/мес</b> за канал «под ключ» (от <b>550 EUR/мес</b> в сети от 3 каналов)\n"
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
    #         "<b>2. Сеть 3+ каналов — от 550 EUR / мес за канал</b>\n"
    #         "• Всё из тарифа «Под ключ» + централизованное управление сетью каналов\n\n"
    #         "<b>📉 Экономия до 50%</b>\n"
    #         "• При бюджете ~1 000 EUR/канал или по сравнению с <i>Veset Nimbus Standard</i> "
    #         "(от $999/мес + AWS оплачивается отдельно) экономия составляет <b>до 5 400 EUR/год</b> на канале "
    #         "или <b>до 16 200 EUR/год</b> для сети из 3 каналов.\n"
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
