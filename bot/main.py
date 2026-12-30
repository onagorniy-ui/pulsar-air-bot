from __future__ import annotations

import argparse
import logging
import re
import sys
import tempfile
from pathlib import Path

from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from bot.admin import (
    CB_LEAD_STATUS_PREFIX,
    cmd_chatid,
    cmd_export,
    cmd_leads,
    cmd_server,
    cmd_stats,
    handle_lead_status_callback,
)
from bot.config import BASE_DIR, BotConfig, load_config
from bot.handlers import (
    CB_LANG_PREFIX,
    CB_SHOW_CASE,
    CB_SHOW_PDF,
    build_brief_conversation,
    handle_lang_callback,
    handle_menu_message,
    handle_show_case_callback,
    handle_show_pdf_callback,
)
from bot.i18n import STRINGS, SUPPORTED_LANGS
from bot.storage import LeadStorage

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
# Не логуємо HTTP-запити httpx/httpcore, щоб токен бота не потрапляв у journalctl
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logger = logging.getLogger("pulsar_air_bot")


def build_application(config: BotConfig, storage: LeadStorage) -> Application:
    """Створює та реєструє всі обробники Telegram Application."""
    application = Application.builder().token(config.bot_token).build()
    application.bot_data["config"] = config
    application.bot_data["storage"] = storage

    # Адмін-команди (працюють і в особистих чатах адмінів, і в адмін-групі)
    application.add_handler(CommandHandler("chatid", cmd_chatid))
    application.add_handler(CommandHandler("leads", cmd_leads))
    application.add_handler(CommandHandler("export", cmd_export))
    application.add_handler(CommandHandler("stats", cmd_stats))
    application.add_handler(CommandHandler("server", cmd_server))
    application.add_handler(
        CallbackQueryHandler(
            handle_lead_status_callback,
            pattern=f"^{CB_LEAD_STATUS_PREFIX}",
        )
    )

    # Покроковий бриф, швидке питання та /start deep-links (має йти ПЕРЕД загальним меню)
    application.add_handler(build_brief_conversation())

    # Загальні клієнтські обробники (тільки приватний чат)
    application.add_handler(
        CallbackQueryHandler(handle_lang_callback, pattern=f"^{CB_LANG_PREFIX}")
    )
    application.add_handler(
        CallbackQueryHandler(handle_show_pdf_callback, pattern=f"^{CB_SHOW_PDF}$")
    )
    application.add_handler(
        CallbackQueryHandler(handle_show_case_callback, pattern=f"^{CB_SHOW_CASE}$")
    )
    application.add_handler(
        MessageHandler(
            filters.ChatType.PRIVATE & filters.TEXT & ~filters.COMMAND,
            handle_menu_message,
        )
    )

    return application


def _extract_placeholders(text: str) -> set[str]:
    return set(re.findall(r"\{([a-zA-Z0-9_]+)\}", text))


def run_self_check() -> int:
    """Офлайн self-check: i18n, SQLite, CSV, PDF та реєстрація хендлерів."""
    print("Pulsar Air Bot self-check:")

    # 1. i18n parity check
    ref_lang = SUPPORTED_LANGS[0]
    ref_keys = set(STRINGS[ref_lang].keys())
    for lang in SUPPORTED_LANGS:
        keys = set(STRINGS[lang].keys())
        missing = ref_keys - keys
        extra = keys - ref_keys
        if missing or extra:
            raise AssertionError(
                f"i18n mismatch for {lang!r}: missing={sorted(missing)}, extra={sorted(extra)}"
            )
        for key in ref_keys:
            val = STRINGS[lang][key]
            if not val.strip():
                raise AssertionError(f"Empty i18n value: {lang}.{key}")
            if _extract_placeholders(val) != _extract_placeholders(STRINGS[ref_lang][key]):
                raise AssertionError(f"Placeholder mismatch: {lang}.{key}")
    print(f"  [OK] i18n: {len(ref_keys)} keys x {len(SUPPORTED_LANGS)} langs")

    # 2. SQLite + CSV export smoke check in temp dir
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "check.db"
        storage = LeadStorage(db_path)
        storage.set_user_lang(1, "uk", username="tester", full_name="Test User")
        lead = storage.create_lead(
            user_id=1,
            username="tester",
            full_name="Test User",
            lang="uk",
            task_type="Запуск нового каналу",
            channels_count="3–5",
            features="Графіка PulsarHTML",
            task_description="Тестовий бриф",
            contact_info="+380501112233",
        )
        assert lead["id"] == 1
        assert storage.update_lead_status(1, "in_progress", "@admin") is not None
        csv_bytes = storage.export_leads_csv()
        assert csv_bytes.startswith(b"\xef\xbb\xbf")
        assert "Тестовий бриф".encode("utf-8") in csv_bytes
    print("  [OK] SQLite WAL + CSV export")

    # 3. PDF asset checks
    pdf_path = BASE_DIR / "assets" / "Pulsar_Air_UA.pdf"
    pdf_path_en = BASE_DIR / "assets" / "Pulsar_Air_EN.pdf"
    for p in (pdf_path, pdf_path_en):
        if not p.is_file() or p.stat().st_size == 0:
            raise AssertionError(f"Missing PDF asset: {p}")
        print(f"  [OK] PDF asset: {p.name} ({p.stat().st_size // 1024} KB)")

    # 4. Application handler registration check (dummy token, no network)
    dummy_cfg = BotConfig(
        bot_token="123456:DUMMY_TOKEN_FOR_SELF_CHECK",
        admin_group_chat_id=None,
        admin_user_ids=(1,),
        pdf_path=pdf_path,
        pdf_path_en=pdf_path_en,
        db_path=Path(tempfile.gettempdir()) / "pulsar_selfcheck_unused.db",
    )
    with tempfile.TemporaryDirectory() as tmp:
        app = build_application(dummy_cfg, LeadStorage(Path(tmp) / "app.db"))
        handler_count = len(app.handlers.get(0, []))
        assert handler_count >= 9, f"Unexpected handler count: {handler_count}"
    print(f"  [OK] Handlers registered: {handler_count}")
    print("SELF-CHECK PASSED")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Pulsar Air Sales Telegram Bot")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Run offline self-check (i18n, SQLite, CSV, PDF, handlers) and exit.",
    )
    args = parser.parse_args()

    if args.check:
        sys.exit(run_self_check())

    config = load_config()
    storage = LeadStorage(config.db_path)
    application = build_application(config, storage)

    logger.info(
        "Запуск Pulsar Air Bot (db=%s, pdf_ua=%s, pdf_en=%s, group=%s, admins=%s)",
        config.db_path,
        config.pdf_path.name,
        config.pdf_path_en.name,
        config.admin_group_chat_id,
        config.admin_user_ids,
    )
    application.run_polling(drop_pending_updates=False)


if __name__ == "__main__":
    main()
