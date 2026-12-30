from __future__ import annotations

import html
import logging
import re
from typing import Any

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    Update,
)
from telegram.constants import ParseMode
from telegram.error import TelegramError
from telegram.ext import (
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from bot.admin import notify_new_lead
from bot.config import BotConfig
from bot.i18n import (
    CHANNEL_COUNT_KEYS,
    DEFAULT_LANG,
    FEATURE_KEYS,
    SUPPORTED_LANGS,
    TASK_TYPE_KEYS,
    all_button_texts,
    lang_display_name,
    normalize_lang,
    t,
)
from bot.storage import LeadStorage

logger = logging.getLogger("pulsar_air_bot.handlers")

# Conversation states for the 6-step lead brief
(
    BRIEF_TASK_TYPE,
    BRIEF_CHANNELS,
    BRIEF_FEATURES,
    BRIEF_DESC,
    BRIEF_CONTACT,
    BRIEF_CONFIRM,
) = range(6)

# Callback data prefixes / constants
CB_LANG_PREFIX = "lang:"
CB_START_BRIEF = "start_brief"
CB_TASK_PREFIX = "brief_task:"
CB_CHANNELS_PREFIX = "brief_ch:"
CB_FEAT_PREFIX = "feat:"
CB_FEAT_DONE = "feat_done"
CB_SKIP_DESC = "brief_skip_desc"
CB_SUBMIT = "brief_submit"
CB_CANCEL = "brief_cancel"


def _h(value: Any) -> str:
    return html.escape(str(value or ""), quote=False)


def _get_deps(context: ContextTypes.DEFAULT_TYPE) -> tuple[BotConfig, LeadStorage]:
    return context.application.bot_data["config"], context.application.bot_data["storage"]


def _user_meta(update: Update) -> tuple[int, str, str]:
    user = update.effective_user
    if user is None:
        return 0, "", ""
    full_name = " ".join(part for part in (user.first_name, user.last_name) if part).strip()
    return int(user.id), (user.username or ""), full_name


def _get_lang(update: Update, context: ContextTypes.DEFAULT_TYPE) -> str:
    _, storage = _get_deps(context)
    user_id, _, _ = _user_meta(update)
    if user_id:
        saved = storage.get_user_lang(user_id)
        if saved in SUPPORTED_LANGS:
            return saved
    cached = context.user_data.get("lang")
    if cached in SUPPORTED_LANGS:
        return str(cached)
    return DEFAULT_LANG


def build_lang_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(
            text=lang_display_name(lang),
            callback_data=f"{CB_LANG_PREFIX}{lang}",
        )
        for lang in SUPPORTED_LANGS
    ]
    return InlineKeyboardMarkup([buttons])


def build_main_menu_keyboard(lang: str) -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(t(lang, "btn_demo"))],
        [
            KeyboardButton(t(lang, "btn_pricing")),
            KeyboardButton(t(lang, "btn_how")),
        ],
        [
            KeyboardButton(t(lang, "btn_case")),
            KeyboardButton(t(lang, "btn_pdf")),
        ],
        [
            KeyboardButton(t(lang, "btn_contacts")),
            KeyboardButton(t(lang, "btn_lang")),
        ],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, is_persistent=True)


def build_cta_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(text=t(lang, "cta_book_demo"), callback_data=CB_START_BRIEF)]]
    )


def build_task_keyboard(lang: str) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text=t(lang, f"brief_task_{key}"),
                callback_data=f"{CB_TASK_PREFIX}{key}",
            )
        ]
        for key in TASK_TYPE_KEYS
    ]
    rows.append(
        [InlineKeyboardButton(text=t(lang, "brief_cancel_btn"), callback_data=CB_CANCEL)]
    )
    return InlineKeyboardMarkup(rows)


def build_channels_keyboard(lang: str) -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(
            text=t(lang, f"brief_ch_{key}"),
            callback_data=f"{CB_CHANNELS_PREFIX}{key}",
        )
        for key in CHANNEL_COUNT_KEYS
    ]
    return InlineKeyboardMarkup(
        [
            buttons[:2],
            buttons[2:],
            [InlineKeyboardButton(text=t(lang, "brief_cancel_btn"), callback_data=CB_CANCEL)],
        ]
    )


def build_features_keyboard(lang: str, selected: set[str]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for key in FEATURE_KEYS:
        label = t(lang, f"brief_feat_{key}")
        prefix = "✅ " if key in selected else "⬜ "
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{prefix}{label}",
                    callback_data=f"{CB_FEAT_PREFIX}{key}",
                )
            ]
        )
    rows.append(
        [
            InlineKeyboardButton(
                text=t(lang, "brief_cancel_btn"),
                callback_data=CB_CANCEL,
            ),
            InlineKeyboardButton(
                text=t(lang, "brief_feat_done"),
                callback_data=CB_FEAT_DONE,
            ),
        ]
    )
    return InlineKeyboardMarkup(rows)


def build_skip_desc_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text=t(lang, "brief_skip_desc"),
                    callback_data=CB_SKIP_DESC,
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "brief_cancel_btn"),
                    callback_data=CB_CANCEL,
                )
            ],
        ]
    )


def build_contact_reply_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [
            [KeyboardButton(t(lang, "brief_share_phone_btn"), request_contact=True)],
            [KeyboardButton(t(lang, "brief_cancel_btn"))],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def build_confirm_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text=t(lang, "brief_cancel_btn"),
                    callback_data=CB_CANCEL,
                ),
                InlineKeyboardButton(
                    text=t(lang, "brief_submit_btn"),
                    callback_data=CB_SUBMIT,
                ),
            ]
        ]
    )


async def _send_welcome(update: Update, lang: str) -> None:
    message = update.effective_message
    if message is None:
        return
    await message.reply_text(
        t(lang, "welcome_text"),
        parse_mode=ParseMode.HTML,
        reply_markup=build_main_menu_keyboard(lang),
        disable_web_page_preview=True,
    )


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Точка входу /start: підтримує deep-link (pdf_en / pdf), вибір мови або меню."""
    message = update.effective_message
    if message is None:
        return ConversationHandler.END
    _, storage = _get_deps(context)
    user_id, username, full_name = _user_meta(update)
    saved_lang = storage.get_user_lang(user_id) if user_id else None
    context.user_data.pop("brief", None)

    args = context.args or []
    if "pdf_en" in args:
        if user_id:
            storage.set_user_lang(user_id, "en", username=username, full_name=full_name)
        context.user_data["lang"] = "en"
        await _send_welcome(update, "en")
        return ConversationHandler.END

    if saved_lang in SUPPORTED_LANGS:
        storage.upsert_user(user_id, username=username, full_name=full_name, lang=None)
        context.user_data["lang"] = saved_lang
        await _send_welcome(update, saved_lang)
    else:
        if user_id:
            storage.upsert_user(user_id, username=username, full_name=full_name, lang=None)
        await message.reply_text(
            t(DEFAULT_LANG, "choose_lang_prompt"),
            reply_markup=build_lang_keyboard(),
        )
    return ConversationHandler.END


async def handle_lang_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Зберігає обрану мову і відкриває головне меню."""
    query = update.callback_query
    if query is None or not query.data:
        return
    raw_lang = query.data[len(CB_LANG_PREFIX) :]
    lang = normalize_lang(raw_lang)
    _, storage = _get_deps(context)
    user_id, username, full_name = _user_meta(update)
    if user_id:
        storage.set_user_lang(user_id, lang, username=username, full_name=full_name)
    context.user_data["lang"] = lang

    await query.answer()
    try:
        await query.edit_message_text(
            t(lang, "lang_saved"),
            parse_mode=ParseMode.HTML,
        )
    except TelegramError:
        pass
    if query.message is not None:
        await query.message.reply_text(
            t(lang, "welcome_text"),
            parse_mode=ParseMode.HTML,
            reply_markup=build_main_menu_keyboard(lang),
            disable_web_page_preview=True,
        )


async def send_pdf_deck(update: Update, context: ContextTypes.DEFAULT_TYPE, lang: str) -> None:
    """Надсилає PDF-презентацію Pulsar Air (UA або EN) з кешуванням Telegram file_id."""
    message = update.effective_message
    if message is None:
        return
    config, _ = _get_deps(context)
    caption = t(lang, "pdf_caption")
    pdf_path = (
        config.pdf_path_en
        if lang == "en" and config.pdf_path_en.is_file()
        else config.pdf_path
    )
    cache_key = f"pdf_file_id:{pdf_path.name}"
    cached_file_id = context.bot_data.get(cache_key)

    if cached_file_id:
        try:
            await message.reply_document(
                document=cached_file_id,
                caption=caption,
                reply_markup=build_cta_keyboard(lang),
            )
            return
        except TelegramError as exc:
            logger.warning("Кешований %s застарів (%s), завантажую файл повторно.", cache_key, exc)
            context.bot_data.pop(cache_key, None)

    if not pdf_path.is_file():
        logger.warning("PDF-файл не знайдено: %s", pdf_path)
        await message.reply_text(
            t(lang, "pdf_missing"),
            parse_mode=ParseMode.HTML,
            reply_markup=build_cta_keyboard(lang),
        )
        return

    with pdf_path.open("rb") as pdf_file:
        sent = await message.reply_document(
            document=pdf_file,
            filename=pdf_path.name,
            caption=caption,
            reply_markup=build_cta_keyboard(lang),
        )
    if sent.document is not None:
        context.bot_data[cache_key] = sent.document.file_id


async def handle_menu_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обробляє натискання кнопок головного меню поза брифом."""
    message = update.effective_message
    if message is None or not message.text:
        return
    text = message.text.strip()
    config, storage = _get_deps(context)
    user_id, username, full_name = _user_meta(update)
    if user_id:
        storage.upsert_user(user_id, username=username, full_name=full_name, lang=None)
    lang = _get_lang(update, context)

    if text in all_button_texts("btn_pricing"):
        await message.reply_text(
            t(lang, "pricing_text"),
            parse_mode=ParseMode.HTML,
            reply_markup=build_cta_keyboard(lang),
            disable_web_page_preview=True,
        )
        return

    if text in all_button_texts("btn_how"):
        await message.reply_text(
            t(lang, "how_it_works_text"),
            parse_mode=ParseMode.HTML,
            reply_markup=build_cta_keyboard(lang),
            disable_web_page_preview=True,
        )
        return

    if text in all_button_texts("btn_case"):
        await message.reply_text(
            t(lang, "case_text"),
            parse_mode=ParseMode.HTML,
            reply_markup=build_cta_keyboard(lang),
            disable_web_page_preview=True,
        )
        return

    if text in all_button_texts("btn_pdf"):
        await send_pdf_deck(update, context, lang)
        return

    if text in all_button_texts("btn_contacts"):
        await message.reply_text(
            t(
                lang,
                "contacts_text",
                contact_name=_h(config.contact_name),
                contact_phone=_h(config.contact_phone),
                contact_email=_h(config.contact_email),
            ),
            parse_mode=ParseMode.HTML,
            reply_markup=build_cta_keyboard(lang),
            disable_web_page_preview=True,
        )
        return

    if text in all_button_texts("btn_lang"):
        await message.reply_text(
            t(lang, "choose_lang_prompt"),
            reply_markup=build_lang_keyboard(),
        )
        return

    await message.reply_text(
        t(lang, "unknown_text"),
        parse_mode=ParseMode.HTML,
        reply_markup=build_main_menu_keyboard(lang),
    )


# ---------------------------------------------------------------------------
# 6-step Lead Brief ConversationHandler
# ---------------------------------------------------------------------------

def _init_brief(context: ContextTypes.DEFAULT_TYPE, lang: str) -> dict[str, Any]:
    brief: dict[str, Any] = {
        "lang": lang,
        "task_type_key": "",
        "channels_key": "",
        "feature_keys": [],
        "description": "",
        "contact": "",
    }
    context.user_data["brief"] = brief
    return brief


def _get_brief(context: ContextTypes.DEFAULT_TYPE, lang: str) -> dict[str, Any]:
    brief = context.user_data.get("brief")
    if isinstance(brief, dict):
        return brief
    return _init_brief(context, lang)


def _brief_features_text(lang: str, feature_keys: list[str]) -> str:
    if not feature_keys:
        return t(lang, "brief_feat_none")
    return ", ".join(t(lang, f"brief_feat_{k}") for k in feature_keys)


async def brief_entry(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Старт покрокового брифу (із кнопки меню, команди /demo або inline CTA)."""
    query = update.callback_query
    if query is not None:
        await query.answer()

    _, storage = _get_deps(context)
    user_id, username, full_name = _user_meta(update)
    if user_id:
        storage.upsert_user(user_id, username=username, full_name=full_name, lang=None)
    lang = _get_lang(update, context)
    _init_brief(context, lang)

    target_msg = query.message if query is not None else update.effective_message
    if target_msg is not None:
        prompt = f"{t(lang, 'brief_intro')}\n\n{t(lang, 'brief_step1_task')}"
        await target_msg.reply_text(
            prompt,
            parse_mode=ParseMode.HTML,
            reply_markup=build_task_keyboard(lang),
        )
    return BRIEF_TASK_TYPE


async def brief_handle_task(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    if query is None or not query.data:
        return BRIEF_TASK_TYPE
    key = query.data[len(CB_TASK_PREFIX) :]
    lang = _get_lang(update, context)
    if key not in TASK_TYPE_KEYS:
        await query.answer()
        return BRIEF_TASK_TYPE

    brief = _get_brief(context, lang)
    brief["task_type_key"] = key
    await query.answer()
    try:
        await query.edit_message_text(
            t(lang, "brief_step2_channels"),
            parse_mode=ParseMode.HTML,
            reply_markup=build_channels_keyboard(lang),
        )
    except TelegramError:
        if query.message is not None:
            await query.message.reply_text(
                t(lang, "brief_step2_channels"),
                parse_mode=ParseMode.HTML,
                reply_markup=build_channels_keyboard(lang),
            )
    return BRIEF_CHANNELS


async def brief_handle_channels(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    if query is None or not query.data:
        return BRIEF_CHANNELS
    key = query.data[len(CB_CHANNELS_PREFIX) :]
    lang = _get_lang(update, context)
    if key not in CHANNEL_COUNT_KEYS:
        await query.answer()
        return BRIEF_CHANNELS

    brief = _get_brief(context, lang)
    brief["channels_key"] = key
    selected: set[str] = set(brief.get("feature_keys") or [])
    await query.answer()
    try:
        await query.edit_message_text(
            t(lang, "brief_step3_features"),
            parse_mode=ParseMode.HTML,
            reply_markup=build_features_keyboard(lang, selected),
        )
    except TelegramError:
        if query.message is not None:
            await query.message.reply_text(
                t(lang, "brief_step3_features"),
                parse_mode=ParseMode.HTML,
                reply_markup=build_features_keyboard(lang, selected),
            )
    return BRIEF_FEATURES


async def brief_handle_feature_toggle(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    query = update.callback_query
    if query is None or not query.data:
        return BRIEF_FEATURES
    key = query.data[len(CB_FEAT_PREFIX) :]
    lang = _get_lang(update, context)
    if key not in FEATURE_KEYS:
        await query.answer()
        return BRIEF_FEATURES

    brief = _get_brief(context, lang)
    current: list[str] = list(brief.get("feature_keys") or [])
    if key in current:
        current.remove(key)
    else:
        current.append(key)
    brief["feature_keys"] = current
    await query.answer()
    try:
        await query.edit_message_reply_markup(
            reply_markup=build_features_keyboard(lang, set(current))
        )
    except TelegramError:
        pass
    return BRIEF_FEATURES


async def brief_handle_features_done(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    query = update.callback_query
    if query is None:
        return BRIEF_FEATURES
    lang = _get_lang(update, context)
    await query.answer()
    try:
        await query.edit_message_text(
            t(lang, "brief_step4_desc"),
            parse_mode=ParseMode.HTML,
            reply_markup=build_skip_desc_keyboard(lang),
        )
    except TelegramError:
        if query.message is not None:
            await query.message.reply_text(
                t(lang, "brief_step4_desc"),
                parse_mode=ParseMode.HTML,
                reply_markup=build_skip_desc_keyboard(lang),
            )
    return BRIEF_DESC


async def _prompt_contact_step(update: Update, lang: str) -> None:
    target = update.effective_message
    if target is None:
        return
    await target.reply_text(
        t(lang, "brief_step5_contact"),
        parse_mode=ParseMode.HTML,
        reply_markup=build_contact_reply_keyboard(lang),
    )


async def brief_handle_desc_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    message = update.effective_message
    if message is None or not message.text:
        return BRIEF_DESC
    lang = _get_lang(update, context)
    desc = message.text.strip()[:1000]
    brief = _get_brief(context, lang)
    brief["description"] = desc
    await _prompt_contact_step(update, lang)
    return BRIEF_CONTACT


async def brief_handle_desc_skip(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    if query is None:
        return BRIEF_DESC
    lang = _get_lang(update, context)
    brief = _get_brief(context, lang)
    brief["description"] = t(lang, "brief_desc_skipped")
    await query.answer()
    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except TelegramError:
        pass
    await _prompt_contact_step(update, lang)
    return BRIEF_CONTACT


async def _show_confirm_step(update: Update, context: ContextTypes.DEFAULT_TYPE, lang: str) -> int:
    message = update.effective_message
    if message is None:
        return BRIEF_CONFIRM
    brief = context.user_data.get("brief") or {}
    task_label = t(lang, f"brief_task_{brief.get('task_type_key') or 'consult'}")
    channels_label = t(lang, f"brief_ch_{brief.get('channels_key') or '1'}")
    features_label = _brief_features_text(lang, list(brief.get("feature_keys") or []))
    desc_label = str(brief.get("description") or t(lang, "brief_desc_skipped"))
    contact_label = str(brief.get("contact") or "")

    summary = t(
        lang,
        "brief_step6_confirm",
        task_type=_h(task_label),
        channels=_h(channels_label),
        features=_h(features_label),
        description=_h(desc_label),
        contact=_h(contact_label),
    )
    await message.reply_text(
        summary,
        parse_mode=ParseMode.HTML,
        reply_markup=build_confirm_keyboard(lang),
    )
    return BRIEF_CONFIRM


async def brief_handle_contact(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    message = update.effective_message
    if message is None:
        return BRIEF_CONTACT
    lang = _get_lang(update, context)
    contact_info = ""

    if message.contact is not None and message.contact.phone_number:
        contact_info = message.contact.phone_number.strip()
        extra_name = " ".join(
            p for p in (message.contact.first_name, message.contact.last_name) if p
        ).strip()
        if extra_name:
            contact_info = f"{contact_info} ({extra_name})"
    elif message.text:
        candidate = message.text.strip()
        if candidate in all_button_texts("brief_cancel_btn"):
            return await brief_cancel(update, context)
        contact_info = candidate[:300]

    if not contact_info:
        await message.reply_text(
            t(lang, "brief_contact_empty"),
            parse_mode=ParseMode.HTML,
            reply_markup=build_contact_reply_keyboard(lang),
        )
        return BRIEF_CONTACT

    brief = _get_brief(context, lang)
    brief["contact"] = contact_info
    return await _show_confirm_step(update, context, lang)


async def brief_handle_submit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    if query is None:
        return ConversationHandler.END
    await query.answer()

    config, storage = _get_deps(context)
    lang = _get_lang(update, context)
    brief = context.user_data.pop("brief", None)
    if not brief:
        await _send_welcome(update, lang)
        return ConversationHandler.END

    user_id, username, full_name = _user_meta(update)
    task_label = t(lang, f"brief_task_{brief.get('task_type_key') or 'consult'}")
    channels_label = t(lang, f"brief_ch_{brief.get('channels_key') or '1'}")
    features_label = _brief_features_text(lang, list(brief.get("feature_keys") or []))
    desc_label = str(brief.get("description") or t(lang, "brief_desc_skipped"))
    contact_label = str(brief.get("contact") or "")

    lead = storage.create_lead(
        user_id=user_id,
        username=username,
        full_name=full_name,
        lang=lang,
        task_type=task_label,
        channels_count=channels_label,
        features=features_label,
        task_description=desc_label,
        contact_info=contact_label,
    )

    try:
        await notify_new_lead(context, config, lead)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Помилка при сповіщенні про лід #%s: %s", lead.get("id"), exc)

    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except TelegramError:
        pass

    target = query.message or update.effective_message
    if target is not None:
        await target.reply_text(
            t(
                lang,
                "brief_submitted",
                lead_id=lead["id"],
                contact_name=_h(config.contact_name),
                contact_phone=_h(config.contact_phone),
            ),
            parse_mode=ParseMode.HTML,
            reply_markup=build_main_menu_keyboard(lang),
        )
    return ConversationHandler.END


async def brief_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    if query is not None:
        await query.answer()
        try:
            await query.edit_message_reply_markup(reply_markup=None)
        except TelegramError:
            pass
    context.user_data.pop("brief", None)
    lang = _get_lang(update, context)
    target = query.message if query is not None else update.effective_message
    if target is not None:
        await target.reply_text(
            t(lang, "brief_cancelled"),
            parse_mode=ParseMode.HTML,
            reply_markup=build_main_menu_keyboard(lang),
        )
    return ConversationHandler.END


async def brief_expect_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    if message is None:
        return
    lang = _get_lang(update, context)
    await message.reply_text(t(lang, "brief_expect_button"), parse_mode=ParseMode.HTML)


def build_brief_conversation() -> ConversationHandler:
    demo_button_regex = (
        "^(" + "|".join(re.escape(txt) for txt in sorted(all_button_texts("btn_demo"))) + ")$"
    )
    return ConversationHandler(
        entry_points=[
            CommandHandler("demo", brief_entry, filters=filters.ChatType.PRIVATE),
            MessageHandler(
                filters.ChatType.PRIVATE & filters.Regex(demo_button_regex),
                brief_entry,
            ),
            CallbackQueryHandler(brief_entry, pattern=f"^{CB_START_BRIEF}$"),
        ],
        states={
            BRIEF_TASK_TYPE: [
                CallbackQueryHandler(brief_handle_task, pattern=f"^{CB_TASK_PREFIX}"),
                MessageHandler(
                    filters.ChatType.PRIVATE & filters.TEXT & ~filters.COMMAND,
                    brief_expect_button,
                ),
            ],
            BRIEF_CHANNELS: [
                CallbackQueryHandler(brief_handle_channels, pattern=f"^{CB_CHANNELS_PREFIX}"),
                MessageHandler(
                    filters.ChatType.PRIVATE & filters.TEXT & ~filters.COMMAND,
                    brief_expect_button,
                ),
            ],
            BRIEF_FEATURES: [
                CallbackQueryHandler(
                    brief_handle_feature_toggle, pattern=f"^{CB_FEAT_PREFIX}"
                ),
                CallbackQueryHandler(brief_handle_features_done, pattern=f"^{CB_FEAT_DONE}$"),
                MessageHandler(
                    filters.ChatType.PRIVATE & filters.TEXT & ~filters.COMMAND,
                    brief_expect_button,
                ),
            ],
            BRIEF_DESC: [
                CallbackQueryHandler(brief_handle_desc_skip, pattern=f"^{CB_SKIP_DESC}$"),
                MessageHandler(
                    filters.ChatType.PRIVATE & filters.TEXT & ~filters.COMMAND,
                    brief_handle_desc_text,
                ),
            ],
            BRIEF_CONTACT: [
                MessageHandler(
                    filters.ChatType.PRIVATE & (filters.CONTACT | (filters.TEXT & ~filters.COMMAND)),
                    brief_handle_contact,
                ),
            ],
            BRIEF_CONFIRM: [
                CallbackQueryHandler(brief_handle_submit, pattern=f"^{CB_SUBMIT}$"),
                MessageHandler(
                    filters.ChatType.PRIVATE & filters.TEXT & ~filters.COMMAND,
                    brief_expect_button,
                ),
            ],
        },
        fallbacks=[
            CallbackQueryHandler(brief_cancel, pattern=f"^{CB_CANCEL}$"),
            CommandHandler("cancel", brief_cancel, filters=filters.ChatType.PRIVATE),
            CommandHandler("start", cmd_start, filters=filters.ChatType.PRIVATE),
        ],
        allow_reentry=True,
        per_message=False,
        name="pulsar_lead_brief",
    )
