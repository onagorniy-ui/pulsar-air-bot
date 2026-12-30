from __future__ import annotations

from datetime import datetime, timezone
import html
import io
import logging
from pathlib import Path
from typing import Any

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.error import TelegramError
from telegram.ext import ContextTypes

from bot.config import BotConfig, read_linux_meminfo, split_message
from bot.storage import LeadStorage, VALID_STATUSES

logger = logging.getLogger("pulsar_air_bot.admin")

CB_LEAD_STATUS_PREFIX = "lead_st:"

STATUS_LABELS = {
    "new": "🆕 Новий",
    "in_progress": "🛠 В роботі",
    "demo_scheduled": "📅 Демо призначено",
    "closed": "✅ Закрито",
}

STATUS_BUTTON_ORDER = ("in_progress", "demo_scheduled", "closed")

HIGH_VALUE_CHANNELS = {"3–5", "3-5", "6+"}
SOURCE_LABELS: dict[str, str] = {
    "pdf_ua": "PDF UA (deep-link)",
    "pdf_en": "PDF EN (deep-link)",
    "demo": "Deep-link /demo",
    "demo_en": "Deep-link /demo_en",
    "calc": "Калькулятор / Тарифи",
    "test": "Тестовий потік (Кейс)",
    "quick_ask": "Швидке питання",
    "menu": "Меню бота",
    "deck": "PDF UA",
    "deck_en": "PDF EN",
}


def _h(value: Any) -> str:
    """Екранує спецсимволи для безпечного HTML-форматування в Telegram."""
    return html.escape(str(value or ""), quote=False)


def status_label(status: str) -> str:
    return STATUS_LABELS.get(status, status)


def is_admin(update: Update, config: BotConfig) -> bool:
    """Перевіряє, чи має користувач або чат права адміністратора."""
    chat = update.effective_chat
    if (
        config.admin_group_chat_id is not None
        and chat is not None
        and chat.id == config.admin_group_chat_id
    ):
        return True
    user = update.effective_user
    if user is not None and user.id in config.admin_user_ids:
        return True
    return False


def _admin_actor_name(update: Update) -> str:
    user = update.effective_user
    if user is None:
        return "admin"
    if user.username:
        return f"@{user.username}"
    full = " ".join(part for part in (user.first_name, user.last_name) if part).strip()
    return full or str(user.id)


def format_lead_card(lead: dict[str, Any]) -> str:
    """Форматує картку ліда для адмін-групи або списку заявок."""
    lead_id = int(lead["id"])
    user_id = int(lead["user_id"])
    full_name = str(lead.get("full_name") or "").strip() or f"User {user_id}"
    username = str(lead.get("username") or "").strip().lstrip("@")
    lang = str(lead.get("lang") or "uk").upper()
    status = str(lead.get("status") or "new")
    updated_by = str(lead.get("updated_by") or "").strip()
    created_at = str(lead.get("created_at") or "").replace("T", " ").replace("+00:00", " UTC")

    user_link = f'<a href="tg://user?id={user_id}">{_h(full_name)}</a>'
    if username:
        user_link += f" (@{_h(username)})"

    channels_raw = str(lead.get("channels_count") or "").strip()
    src = str(lead.get("source") or "").strip()

    lines = [
        f"🔔 <b>Новий лід #{lead_id} — Pulsar Air</b>",
    ]
    if channels_raw in HIGH_VALUE_CHANNELS:
        lines.append("🔥 <b>HIGH VALUE (3+ канали / 1 500+ EUR/міс)</b>")
    lines.extend(
        [
            f"📌 Статус: <b>{_h(status_label(status))}</b>",
            f"👤 Клієнт: {user_link} [<code>{user_id}</code>]",
            f"🌐 Мова: <code>{_h(lang)}</code>",
        ]
    )
    if src:
        lines.append(f"📍 Джерело: <code>{_h(SOURCE_LABELS.get(src, src))}</code>")
    lines.extend(
        [
            f"🎯 Задача: {_h(lead.get('task_type'))}",
            f"📺 Каналів: {_h(lead.get('channels_count'))}",
            f"🧩 Потрібно: {_h(lead.get('features'))}",
            f"📝 Коментар: {_h(lead.get('task_description'))}",
            f"📞 Контакт: <b>{_h(lead.get('contact_info'))}</b>",
            f"🕒 Створено: {_h(created_at)}",
        ]
    )
    if updated_by:
        lines.append(f"✍️ Оновив: {_h(updated_by)}")
    return "\n".join(lines)


def lead_status_keyboard(
    lead_id: int,
    current_status: str,
    username: str = "",
) -> InlineKeyboardMarkup:
    """Інлайн-клавіатура для швидкої зміни статусу ліда."""
    rows: list[list[InlineKeyboardButton]] = []
    clean_user = username.strip().lstrip("@")
    if clean_user:
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"💬 Написати @{clean_user}",
                    url=f"https://t.me/{clean_user}",
                )
            ]
        )

    buttons: list[InlineKeyboardButton] = []
    for st in STATUS_BUTTON_ORDER:
        label = status_label(st)
        if st == current_status:
            label = f"• {label} •"
        buttons.append(
            InlineKeyboardButton(
                text=label,
                callback_data=f"{CB_LEAD_STATUS_PREFIX}{lead_id}:{st}",
            )
        )
    rows.extend([buttons[:2], buttons[2:]])
    return InlineKeyboardMarkup(rows)


async def notify_new_lead(
    context: ContextTypes.DEFAULT_TYPE,
    config: BotConfig,
    lead: dict[str, Any],
) -> int:
    """Надсилає картку нового ліда в адмін-групу або особисто адмінам. Повертає кількість доставок."""
    if config.admin_group_chat_id is None and not config.admin_user_ids:
        logger.warning(
            "Лід #%s збережено в SQLite, але немає отримувачів сповіщень "
            "(задайте ADMIN_GROUP_CHAT_ID або ADMIN_USER_IDS).",
            lead.get("id"),
        )
        return 0

    text = format_lead_card(lead)
    markup = lead_status_keyboard(
        int(lead["id"]),
        str(lead.get("status") or "new"),
        username=str(lead.get("username") or ""),
    )
    sent = 0

    if config.admin_group_chat_id is not None:
        try:
            await context.bot.send_message(
                chat_id=config.admin_group_chat_id,
                text=text,
                parse_mode=ParseMode.HTML,
                reply_markup=markup,
                disable_web_page_preview=True,
            )
            sent += 1
        except TelegramError as exc:
            logger.error(
                "Не вдалося надіслати лід #%s у адмін-групу %s: %s",
                lead.get("id"),
                config.admin_group_chat_id,
                exc,
            )

    if sent == 0 and config.admin_user_ids:
        if config.admin_group_chat_id is not None:
            logger.warning(
                "Fallback сповіщення для ліда #%s: надсилаємо адмінам напряму (%s).",
                lead.get("id"),
                config.admin_user_ids,
            )
        for chat_id in config.admin_user_ids:
            try:
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=text,
                    parse_mode=ParseMode.HTML,
                    reply_markup=markup,
                    disable_web_page_preview=True,
                )
                sent += 1
            except TelegramError as exc:
                logger.error(
                    "Не вдалося надіслати лід #%s адміну %s: %s",
                    lead.get("id"),
                    chat_id,
                    exc,
                )
    return sent


def _get_deps(context: ContextTypes.DEFAULT_TYPE) -> tuple[BotConfig, LeadStorage]:
    return context.application.bot_data["config"], context.application.bot_data["storage"]


async def cmd_chatid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Повертає chat_id, тип чату і user_id (для початкового налаштування групи)."""
    message = update.effective_message
    chat = update.effective_chat
    user = update.effective_user
    if message is None or chat is None:
        return

    config, _ = _get_deps(context)
    # Якщо адмінів ще не налаштовано — дозволяємо всім для bootstrap-налаштування.
    bootstrap_open = config.admin_group_chat_id is None and not config.admin_user_ids
    if not bootstrap_open and not is_admin(update, config):
        return

    uid_text = str(user.id) if user is not None else "—"
    text = (
        "🆔 <b>Ідентифікатори чату</b>\n\n"
        f"• <code>chat_id</code>: <code>{chat.id}</code>\n"
        f"• Тип чату: <code>{_h(chat.type)}</code>\n"
        f"• Ваш <code>user_id</code>: <code>{_h(uid_text)}</code>"
    )
    if chat.type in ("group", "supergroup"):
        text += (
            "\n\nДодайте у файл <code>.env</code>:\n"
            f"<code>ADMIN_GROUP_CHAT_ID={chat.id}</code>"
        )
    await message.reply_text(text, parse_mode=ParseMode.HTML)


async def cmd_leads(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показує останні ліди (за замовчуванням 10, максимум 50)."""
    message = update.effective_message
    if message is None:
        return
    config, storage = _get_deps(context)
    if not is_admin(update, config):
        return

    limit = 10
    status_filter: str | None = None
    for raw_arg in context.args or ():
        arg = raw_arg.strip()
        if not arg:
            continue
        try:
            limit = max(1, min(50, int(arg)))
            continue
        except ValueError:
            pass
        if arg in VALID_STATUSES:
            status_filter = arg
        else:
            await message.reply_text(
                f"⚠️ Невідомий параметр <code>{_h(arg)}</code>. "
                f"Доступні статуси: <code>{', '.join(VALID_STATUSES)}</code>.",
                parse_mode=ParseMode.HTML,
            )
            return

    leads = storage.list_leads(limit=limit, status=status_filter)
    if not leads:
        if status_filter is not None:
            await message.reply_text(
                f"📭 Заявок зі статусом «{status_label(status_filter)}» поки що немає."
            )
        else:
            await message.reply_text("📭 Заявок поки що немає.")
        return

    blocks = [format_lead_card(lead) for lead in leads]
    header = (
        f"📋 <b>Останні {len(leads)} лідів ({_h(status_label(status_filter))})</b>"
        if status_filter is not None
        else f"📋 <b>Останні {len(leads)} лідів</b>"
    )
    full_text = f"{header}\n\n" + "\n\n────────────\n\n".join(blocks)
    for chunk in split_message(full_text, max_len=3900):
        await message.reply_text(
            chunk,
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
        )


async def cmd_export(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Відправляє CSV-експорт усіх лідів (UTF-8 з BOM для Excel)."""
    message = update.effective_message
    if message is None:
        return
    config, storage = _get_deps(context)
    if not is_admin(update, config):
        return

    csv_bytes = storage.export_leads_csv()
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    filename = f"pulsar_leads_{today}.csv"
    stats = storage.get_stats()
    bio = io.BytesIO(csv_bytes)
    bio.name = filename
    await message.reply_document(
        document=bio,
        filename=filename,
        caption=f"📊 Експорт лідів Pulsar Air (всього записів: {stats['total_leads']})",
    )


async def cmd_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показує статистику користувачів і лідів."""
    message = update.effective_message
    if message is None:
        return
    config, storage = _get_deps(context)
    if not is_admin(update, config):
        return

    stats = storage.get_stats()
    users_by_lang = stats["users_by_lang"]
    lang_line = (
        ", ".join(f"{k.upper()}: {v}" for k, v in sorted(users_by_lang.items()))
        if users_by_lang
        else "немає"
    )
    leads_by_status = stats["leads_by_status"]
    status_lines = [
        f"  • {_h(status_label(st))}: <b>{leads_by_status.get(st, 0)}</b>"
        for st in VALID_STATUSES
    ]

    text = "\n".join(
        [
            "📈 <b>Статистика Pulsar Air Bot</b>",
            "",
            f"👥 Користувачів: <b>{stats['total_users']}</b> ({_h(lang_line)})",
            f"📥 Всього лідів: <b>{stats['total_leads']}</b>",
            f"🗓 За останні 7 днів: <b>{stats['leads_last_7_days']}</b>",
            "",
            "За статусами:",
            *status_lines,
        ]
    )
    await message.reply_text(text, parse_mode=ParseMode.HTML)


def _format_kb_mb(kb: int) -> str:
    return f"{kb / 1024:.0f} MB"


async def cmd_server(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показує стан пам'яті сервера, розмір SQLite та кількість лідів."""
    message = update.effective_message
    if message is None:
        return
    config, storage = _get_deps(context)
    if not is_admin(update, config):
        return

    stats = storage.get_stats()
    db_path = Path(storage.db_path)
    db_size_kb = (db_path.stat().st_size / 1024.0) if db_path.is_file() else 0.0

    lines = [
        "🖥 <b>Стан сервера Pulsar Air Bot</b>",
        "",
        f"🗄 SQLite: <code>{_h(db_path.name)}</code> ({db_size_kb:.1f} KB)",
        f"📥 Лідів у базі: <b>{stats['total_leads']}</b>",
        f"👥 Користувачів: <b>{stats['total_users']}</b>",
        f"📄 PDF UA на місці: <b>{'так' if config.pdf_path.is_file() else 'ні'}</b>",
        f"📄 PDF EN на місці: <b>{'так' if config.pdf_path_en.is_file() else 'ні'}</b>",
    ]

    mem = read_linux_meminfo()
    if mem is not None:
        ram_used = max(0, mem["MemTotal"] - mem["MemAvailable"])
        swap_used = max(0, mem["SwapTotal"] - mem["SwapFree"])
        lines.extend(
            [
                "",
                f"🧠 RAM: {_format_kb_mb(ram_used)} / {_format_kb_mb(mem['MemTotal'])}",
                f"💾 Swap: {_format_kb_mb(swap_used)} / {_format_kb_mb(mem['SwapTotal'])}",
            ]
        )
    else:
        lines.append("\n🧠 RAM/Swap: доступно лише на Linux (GCP VM)")

    await message.reply_text("\n".join(lines), parse_mode=ParseMode.HTML)


async def handle_lead_status_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Обробляє натискання кнопок зміни статусу ліда в адмін-групі або адмін-DM."""
    query = update.callback_query
    if query is None or not query.data:
        return

    config, storage = _get_deps(context)
    if not is_admin(update, config):
        await query.answer("⛔ Недостатньо прав.", show_alert=True)
        return

    payload = query.data[len(CB_LEAD_STATUS_PREFIX) :]
    try:
        raw_id, new_status = payload.split(":", 1)
        lead_id = int(raw_id)
    except ValueError:
        await query.answer("Некоректні дані кнопки.", show_alert=True)
        return

    if new_status not in VALID_STATUSES:
        await query.answer("Невідомий статус.", show_alert=True)
        return

    actor = _admin_actor_name(update)
    updated = storage.update_lead_status(lead_id, new_status, actor)
    if updated is None:
        await query.answer(f"Лід #{lead_id} не знайдено.", show_alert=True)
        return

    await query.answer(f"Статус оновлено: {status_label(new_status)}")
    try:
        await query.edit_message_text(
            text=format_lead_card(updated),
            parse_mode=ParseMode.HTML,
            reply_markup=lead_status_keyboard(
                lead_id,
                new_status,
                username=str(updated.get("username") or ""),
            ),
            disable_web_page_preview=True,
        )
    except TelegramError as exc:
        logger.debug("Не вдалося оновити повідомлення ліда #%s: %s", lead_id, exc)
