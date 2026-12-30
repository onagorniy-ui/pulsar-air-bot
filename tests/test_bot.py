from __future__ import annotations

import csv
import io
import os
import string
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from telegram.constants import ParseMode
from telegram.ext import ConversationHandler

from bot import admin, config, handlers, i18n
from bot.storage import LeadStorage, VALID_STATUSES


def _make_config(
    tmp_path: Path,
    *,
    admin_group_chat_id: int | None = -1001234567890,
    admin_user_ids: tuple[int, ...] = (101, 202),
) -> config.BotConfig:
    return config.BotConfig(
        bot_token="123456:TEST-TOKEN",
        admin_group_chat_id=admin_group_chat_id,
        admin_user_ids=admin_user_ids,
        pdf_path=tmp_path / "Pulsar_Air_UA.pdf",
        pdf_path_en=tmp_path / "Pulsar_Air_EN.pdf",
        db_path=tmp_path / "pulsar_leads.db",
    )


def _make_context(
    cfg: config.BotConfig,
    storage: LeadStorage,
) -> MagicMock:
    ctx = MagicMock()
    ctx.application = MagicMock()
    ctx.application.bot_data = {"config": cfg, "storage": storage}
    ctx.bot = MagicMock()
    ctx.bot.send_message = AsyncMock()
    ctx.user_data = {}
    ctx.bot_data = {}
    ctx.args = []
    return ctx


def _make_update(
    *,
    user_id: int = 555,
    username: str = "testuser",
    first_name: str = "Ivan",
    last_name: str = "Petrenko",
    chat_id: int = 555,
    chat_type: str = "private",
    text: str | None = None,
    contact: SimpleNamespace | None = None,
    callback_data: str | None = None,
) -> MagicMock:
    user = SimpleNamespace(
        id=user_id,
        username=username,
        first_name=first_name,
        last_name=last_name,
    )
    chat = SimpleNamespace(id=chat_id, type=chat_type)

    message = MagicMock()
    message.text = text
    message.contact = contact
    message.reply_text = AsyncMock()
    message.reply_document = AsyncMock()

    query = None
    if callback_data is not None:
        query = MagicMock()
        query.data = callback_data
        query.message = message
        query.answer = AsyncMock()
        query.edit_message_text = AsyncMock()
        query.edit_message_reply_markup = AsyncMock()

    upd = MagicMock()
    upd.effective_user = user
    upd.effective_chat = chat
    upd.effective_message = message
    upd.callback_query = query
    return upd


class ConfigTests(unittest.TestCase):
    def test_parse_env_lines_comments_quotes_export_and_inline_comments(self) -> None:
        raw = "\n".join(
            [
                "# Full-line comment",
                "   ",
                "INVALID_LINE_WITHOUT_EQUALS",
                "=missing_key",
                'TELEGRAM_BOT_TOKEN="123:ABC" # inline comment ignored inside? no, quotes stripped first',
                "QUOTED_DOUBLE=\"hello world\"",
                "QUOTED_SINGLE='single value'",
                "export ADMIN_GROUP_CHAT_ID=-100999888 # inline comment",
                "export   PLAIN_KEY = value_with_comment # trailing note",
                "HASH_NO_SPACE=abc#def",
            ]
        )
        parsed = config.parse_env_lines(raw)
        self.assertNotIn("INVALID_LINE_WITHOUT_EQUALS", parsed)
        self.assertEqual(parsed["QUOTED_DOUBLE"], "hello world")
        self.assertEqual(parsed["QUOTED_SINGLE"], "single value")
        self.assertEqual(parsed["ADMIN_GROUP_CHAT_ID"], "-100999888")
        self.assertEqual(parsed["PLAIN_KEY"], "value_with_comment")
        self.assertEqual(parsed["HASH_NO_SPACE"], "abc#def")
        # Quotes with inline comment after closing quote remain raw unless stripped; verify basic quoted case:
        quoted = config.parse_env_lines('TOKEN="abc:xyz"\nexport MODE=\'prod\'')
        self.assertEqual(quoted["TOKEN"], "abc:xyz")
        self.assertEqual(quoted["MODE"], "prod")

    def test_parse_admin_user_ids_formats_dedup_and_invalid(self) -> None:
        self.assertEqual(config.parse_admin_user_ids(""), ())
        self.assertEqual(config.parse_admin_user_ids("   "), ())
        self.assertEqual(
            config.parse_admin_user_ids("101, 202 303,101,  202  404"),
            (101, 202, 303, 404),
        )
        with self.assertRaises(RuntimeError):
            config.parse_admin_user_ids("101, not_an_int, 202")

    def test_load_config_missing_token_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            missing_env = Path(tmpdir) / ".env"
            with patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(RuntimeError):
                    config.load_config(env_path=missing_env)

    def test_load_config_valid_group_and_admins(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            missing_env = Path(tmpdir) / ".env"
            env = {
                "TELEGRAM_BOT_TOKEN": "999:VALID",
                "ADMIN_GROUP_CHAT_ID": "-100555666777",
                "ADMIN_USER_IDS": "11, 22, 11, 33",
            }
            with patch.dict(os.environ, env, clear=True):
                cfg = config.load_config(env_path=missing_env)

            self.assertEqual(cfg.bot_token, "999:VALID")
            self.assertEqual(cfg.admin_group_chat_id, -100555666777)
            self.assertEqual(cfg.admin_user_ids, (11, 22, 33))

    def test_load_config_empty_admins_logs_warning_without_crashing(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            missing_env = Path(tmpdir) / ".env"
            with patch.dict(os.environ, {"TELEGRAM_BOT_TOKEN": "999:VALID"}, clear=True):
                with self.assertLogs(config.logger, level="WARNING") as cm:
                    cfg = config.load_config(env_path=missing_env)

            self.assertIsNone(cfg.admin_group_chat_id)
            self.assertEqual(cfg.admin_user_ids, ())
            self.assertTrue(any("ADMIN_GROUP_CHAT_ID" in msg for msg in cm.output))

    def test_parse_meminfo_text(self) -> None:
        sample = (
            "MemTotal:       16384000 kB\n"
            "MemFree:         2048000 kB\n"
            "MemAvailable:    8192000 kB\n"
            "SwapTotal:       1048576 kB\n"
            "SwapFree:         524288 kB\n"
        )
        parsed = config.parse_meminfo_text(sample)
        self.assertEqual(
            parsed,
            {
                "MemTotal": 16384000,
                "MemAvailable": 8192000,
                "SwapTotal": 1048576,
                "SwapFree": 524288,
            },
        )

        fallback_sample = "MemTotal: 4000 kB\nMemFree: 1500 kB\n"
        parsed_fallback = config.parse_meminfo_text(fallback_sample)
        self.assertEqual(parsed_fallback["MemAvailable"], 1500)
        self.assertEqual(parsed_fallback["SwapTotal"], 0)

    def test_split_message_short_multiline_and_very_long_single_line(self) -> None:
        self.assertEqual(config.split_message("short text", max_len=50), ["short text"])

        lines = "\n".join(f"line-{i:02d}-abcdefghij" for i in range(10))
        chunks = config.split_message(lines, max_len=45)
        self.assertGreater(len(chunks), 1)
        for chunk in chunks:
            self.assertLessEqual(len(chunk), 45)
        self.assertEqual("\n".join(chunks), lines)

        long_single = "A" * 95
        long_chunks = config.split_message(long_single, max_len=40)
        self.assertEqual([len(c) for c in long_chunks], [40, 40, 15])
        self.assertEqual("".join(long_chunks), long_single)


class I18nTests(unittest.TestCase):
    @staticmethod
    def _extract_placeholders(template: str) -> set[str]:
        formatter = string.Formatter()
        return {
            field_name
            for _, field_name, _, _ in formatter.parse(template)
            if field_name is not None
        }

    def test_key_parity_and_non_empty_values(self) -> None:
        self.assertEqual(set(i18n.SUPPORTED_LANGS), {"uk", "en"})
        base_keys = set(i18n.STRINGS["uk"].keys())
        for lang in i18n.SUPPORTED_LANGS:
            lang_dict = i18n.STRINGS[lang]
            self.assertEqual(set(lang_dict.keys()), base_keys, f"Key mismatch for {lang}")
            for key, value in lang_dict.items():
                self.assertIsInstance(value, str)
                self.assertTrue(value.strip(), f"Empty value for {lang}.{key}")

    def test_placeholders_match_across_all_languages(self) -> None:
        base_lang = i18n.SUPPORTED_LANGS[0]
        for key in i18n.STRINGS[base_lang]:
            expected = self._extract_placeholders(i18n.STRINGS[base_lang][key])
            for lang in i18n.SUPPORTED_LANGS[1:]:
                actual = self._extract_placeholders(i18n.STRINGS[lang][key])
                self.assertEqual(
                    actual,
                    expected,
                    f"Placeholder mismatch for key={key!r} in lang={lang!r}",
                )

    def test_pricing_facts_present_in_all_languages(self) -> None:
        required_facts = ("700", "500", "99.5", "200", "35")
        for lang in i18n.SUPPORTED_LANGS:
            pricing = i18n.STRINGS[lang]["pricing_text"]
            for fact in required_facts:
                self.assertIn(fact, pricing, f"Missing {fact!r} in {lang}.pricing_text")
            for key in ("choose_lang_prompt", "welcome_text", "pricing_text"):
                self.assertNotIn("550", i18n.STRINGS[lang][key], f"Old 550 EUR found in {lang}.{key}")
        self.assertIn("6 000", i18n.STRINGS["uk"]["pricing_text"])
        self.assertIn("18 000", i18n.STRINGS["uk"]["pricing_text"])
        self.assertIn("6,000", i18n.STRINGS["en"]["pricing_text"])
        self.assertIn("18,000", i18n.STRINGS["en"]["pricing_text"])

    def test_all_button_texts_btn_demo_distinct(self) -> None:
        texts = i18n.all_button_texts("btn_demo")
        self.assertEqual(len(texts), 2)

    def test_updated_copy_and_button_labels(self) -> None:
        self.assertEqual(i18n.t("uk", "btn_pricing"), "💰 Тарифи і економіка")
        self.assertEqual(i18n.FEATURE_KEYS[0], "playout")
        self.assertEqual(i18n.t("uk", "brief_feat_playout"), "📺 Плейаут (ядро та ефірна сітка)")
        for lang in i18n.SUPPORTED_LANGS:
            self.assertNotIn("CasparCG", i18n.t(lang, "case_text"))
            feat_last_row = handlers.build_features_keyboard(lang, set()).inline_keyboard[-1]
            self.assertEqual(
                [b.callback_data for b in feat_last_row],
                [handlers.CB_BACK, handlers.CB_CANCEL, handlers.CB_FEAT_DONE],
            )
            confirm_row = handlers.build_confirm_keyboard(lang).inline_keyboard[0]
            self.assertEqual(
                [b.callback_data for b in confirm_row],
                [handlers.CB_BACK, handlers.CB_CANCEL, handlers.CB_SUBMIT],
            )
            for forbidden in ("нічне відновлення", "overnight", "Veset FAST", "30.12.2026"):
                self.assertNotIn(forbidden, i18n.t(lang, "how_it_works_text"))
                self.assertNotIn(forbidden, i18n.t(lang, "pricing_text"))
            self.assertIn("Galaxy Solutions", i18n.t(lang, "welcome_text"))
            self.assertNotIn("brief_task_multi", i18n.STRINGS[lang])

    def test_no_personal_contacts_in_code_or_i18n(self) -> None:
        for lang in i18n.SUPPORTED_LANGS:
            self.assertNotIn("btn_contacts", i18n.STRINGS[lang])
            self.assertNotIn("contacts_text", i18n.STRINGS[lang])
            submitted = i18n.t(lang, "brief_submitted", lead_id=42)
            self.assertIn("#42", submitted)
        for rel in ("bot/i18n.py", "bot/config.py"):
            content = (PROJECT_ROOT / rel).read_text(encoding="utf-8")
            for forbidden in ("441 26 39", "nagorniy", "Нагорний"):
                self.assertNotIn(forbidden, content, f"Found {forbidden!r} in {rel}")

    def test_normalize_lang(self) -> None:
        self.assertEqual(i18n.normalize_lang(None), i18n.DEFAULT_LANG)
        self.assertEqual(i18n.normalize_lang(""), i18n.DEFAULT_LANG)
        self.assertEqual(i18n.normalize_lang("de"), i18n.DEFAULT_LANG)
        self.assertEqual(i18n.normalize_lang("ua"), "uk")
        self.assertEqual(i18n.normalize_lang("EN_US"), "en")
        self.assertEqual(i18n.normalize_lang("ru-RU"), i18n.DEFAULT_LANG)


class StorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmpdir.name) / "test_leads.db"
        self.storage = LeadStorage(self.db_path)

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_upsert_user_preserves_lang_and_set_user_lang_updates(self) -> None:
        self.assertIsNone(self.storage.get_user_lang(1001))

        lang1 = self.storage.upsert_user(1001, username="u1", full_name="User One", lang="en")
        self.assertEqual(lang1, "en")
        self.assertEqual(self.storage.get_user_lang(1001), "en")

        # Updating metadata with lang=None must preserve existing language
        lang2 = self.storage.upsert_user(
            1001, username="u1_new", full_name="User One Renamed", lang=None
        )
        self.assertEqual(lang2, "en")
        self.assertEqual(self.storage.get_user_lang(1001), "en")

        self.storage.set_user_lang(1001, "ru", username="u1_new", full_name="User One Renamed")
        self.assertEqual(self.storage.get_user_lang(1001), "ru")

    def test_create_get_list_leads_ordering_and_update_status(self) -> None:
        lead1 = self.storage.create_lead(
            user_id=1,
            username="alice",
            full_name="Alice",
            lang="en",
            task_type="New FAST",
            channels_count="1",
            features="Graphics",
            task_description="Need playout",
            contact_info="@alice",
        )
        lead2 = self.storage.create_lead(
            user_id=2,
            username="bob",
            full_name="Bob",
            lang="uk",
            task_type="Migration",
            channels_count="3-5",
            features="MoonIngest",
            task_description="Міграція каналу",
            contact_info="+380501112233",
        )

        fetched = self.storage.get_lead(lead1["id"])
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched["username"], "alice")
        self.assertEqual(fetched["status"], "new")

        ordered = self.storage.list_leads(limit=10)
        self.assertEqual([item["id"] for item in ordered], [lead2["id"], lead1["id"]])

        for st in VALID_STATUSES:
            updated = self.storage.update_lead_status(lead1["id"], st, "@admin")
            self.assertIsNotNone(updated)
            self.assertEqual(updated["status"], st)
            self.assertEqual(updated["updated_by"], "@admin")

        with self.assertRaises(ValueError):
            self.storage.update_lead_status(lead1["id"], "invalid_status", "@admin")

        self.assertIsNone(self.storage.update_lead_status(999999, "closed", "@admin"))

    def test_get_stats_accuracy(self) -> None:
        self.storage.upsert_user(1, lang="uk")
        self.storage.upsert_user(2, lang="en")
        self.storage.upsert_user(3, lang="uk")

        l1 = self.storage.create_lead(
            user_id=1,
            username="u1",
            full_name="U1",
            lang="uk",
            task_type="T1",
            channels_count="1",
            features="F1",
            task_description="D1",
            contact_info="C1",
        )
        l2 = self.storage.create_lead(
            user_id=2,
            username="u2",
            full_name="U2",
            lang="en",
            task_type="T2",
            channels_count="2",
            features="F2",
            task_description="D2",
            contact_info="C2",
        )
        self.storage.update_lead_status(l2["id"], "demo_scheduled", "@mgr")

        # Insert an older lead (> 7 days ago) directly to verify leads_last_7_days filtering
        with self.storage._connect() as conn:
            with conn:
                conn.execute(
                    """
                    INSERT INTO leads (
                        user_id, username, full_name, lang, task_type,
                        channels_count, features, task_description, contact_info,
                        status, updated_by, created_at, updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'closed', '@old', ?, ?)
                    """,
                    (
                        3,
                        "u3",
                        "U3",
                        "uk",
                        "Old",
                        "1",
                        "None",
                        "Old desc",
                        "C3",
                        "2020-01-01T00:00:00+00:00",
                        "2020-01-01T00:00:00+00:00",
                    ),
                )

        stats = self.storage.get_stats()
        self.assertEqual(stats["total_users"], 3)
        self.assertEqual(stats["users_by_lang"], {"uk": 2, "en": 1})
        self.assertEqual(stats["total_leads"], 3)
        self.assertEqual(
            stats["leads_by_status"],
            {
                "new": 1,
                "in_progress": 0,
                "demo_scheduled": 1,
                "closed": 1,
            },
        )
        self.assertEqual(stats["leads_last_7_days"], 2)
        self.assertEqual(l1["status"], "new")

    def test_export_leads_csv_bom_and_cyrillic(self) -> None:
        self.storage.create_lead(
            user_id=77,
            username="kyrylo",
            full_name="Кирило Тест",
            lang="uk",
            task_type="Запуск FAST-каналу",
            channels_count="3–5",
            features="Графіка PulsarHTML",
            task_description="Потрібне 24/7 мовлення та транскодування",
            contact_info="+380 67 000 00 00",
        )
        raw_csv = self.storage.export_leads_csv()
        self.assertTrue(raw_csv.startswith(b"\xef\xbb\xbf"))

        decoded = raw_csv.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(decoded))
        rows = list(reader)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["full_name"], "Кирило Тест")
        self.assertEqual(rows[0]["task_type"], "Запуск FAST-каналу")
        self.assertEqual(rows[0]["task_description"], "Потрібне 24/7 мовлення та транскодування")


class AdminTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)
        self.cfg = _make_config(
            self.tmp_path,
            admin_group_chat_id=-100999,
            admin_user_ids=(101, 202),
        )
        self.storage = LeadStorage(self.cfg.db_path)

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_is_admin(self) -> None:
        admin_user_upd = _make_update(user_id=101, chat_id=101)
        admin_group_upd = _make_update(user_id=9999, chat_id=-100999, chat_type="supergroup")
        random_upd = _make_update(user_id=8888, chat_id=8888)

        self.assertTrue(admin.is_admin(admin_user_upd, self.cfg))
        self.assertTrue(admin.is_admin(admin_group_upd, self.cfg))
        self.assertFalse(admin.is_admin(random_upd, self.cfg))

    def test_format_lead_card_escapes_html(self) -> None:
        lead = {
            "id": 42,
            "user_id": 777,
            "full_name": "Evil <script>alert(1)</script>",
            "username": "bad&user",
            "lang": "uk",
            "status": "new",
            "task_type": "A & B > C",
            "channels_count": "3–5",
            "features": "<img src=x>",
            "task_description": "x > y & z < w",
            "contact_info": "<script>x</script>",
            "created_at": "2026-12-30T10:00:00+00:00",
        }
        card = admin.format_lead_card(lead)
        self.assertNotIn("<script>", card)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", card)
        self.assertIn("bad&amp;user", card)
        self.assertIn("A &amp; B &gt; C", card)
        self.assertIn("x &gt; y &amp; z &lt; w", card)

    def test_lead_status_keyboard_callback_data(self) -> None:
        markup = admin.lead_status_keyboard(15, "in_progress")
        all_buttons = [btn for row in markup.inline_keyboard for btn in row]
        callbacks = [btn.callback_data for btn in all_buttons]
        self.assertEqual(
            callbacks,
            [
                "lead_st:15:in_progress",
                "lead_st:15:demo_scheduled",
                "lead_st:15:closed",
            ],
        )
        self.assertTrue(all_buttons[0].text.startswith("• "))

    async def test_notify_new_lead_group_and_fallback_to_admin_users(self) -> None:
        lead = self.storage.create_lead(
            user_id=300,
            username="client",
            full_name="Client",
            lang="uk",
            task_type="Migration",
            channels_count="2",
            features="Redundancy",
            task_description="Test",
            contact_info="@client",
        )

        # Case 1: admin_group_chat_id is set -> send only to group
        ctx_group = _make_context(self.cfg, self.storage)
        sent_group = await admin.notify_new_lead(ctx_group, self.cfg, lead)
        self.assertEqual(sent_group, 1)
        ctx_group.bot.send_message.assert_awaited_once()
        self.assertEqual(
            ctx_group.bot.send_message.await_args.kwargs["chat_id"],
            -100999,
        )
        self.assertEqual(
            ctx_group.bot.send_message.await_args.kwargs["parse_mode"],
            ParseMode.HTML,
        )

        # Case 2: admin_group_chat_id is None -> fall back to all admin_user_ids
        cfg_dm = _make_config(
            self.tmp_path,
            admin_group_chat_id=None,
            admin_user_ids=(101, 202),
        )
        ctx_dm = _make_context(cfg_dm, self.storage)
        sent_dm = await admin.notify_new_lead(ctx_dm, cfg_dm, lead)
        self.assertEqual(sent_dm, 2)
        sent_chat_ids = [
            call.kwargs["chat_id"] for call in ctx_dm.bot.send_message.await_args_list
        ]
        self.assertEqual(sent_chat_ids, [101, 202])

    async def test_handle_lead_status_callback_admin_and_non_admin(self) -> None:
        lead = self.storage.create_lead(
            user_id=300,
            username="client",
            full_name="Client",
            lang="en",
            task_type="New FAST",
            channels_count="1",
            features="Graphics",
            task_description="Hello",
            contact_info="@client",
        )
        ctx = _make_context(self.cfg, self.storage)

        # Non-admin rejected
        non_admin_upd = _make_update(
            user_id=9999,
            chat_id=9999,
            callback_data=f"lead_st:{lead['id']}:in_progress",
        )
        await admin.handle_lead_status_callback(non_admin_upd, ctx)
        non_admin_upd.callback_query.answer.assert_awaited_once()
        self.assertTrue(
            non_admin_upd.callback_query.answer.await_args.kwargs.get("show_alert")
        )
        non_admin_upd.callback_query.edit_message_text.assert_not_awaited()
        self.assertEqual(self.storage.get_lead(lead["id"])["status"], "new")

        # Admin updates status and edits message
        admin_upd = _make_update(
            user_id=101,
            username="boss",
            chat_id=101,
            callback_data=f"lead_st:{lead['id']}:demo_scheduled",
        )
        await admin.handle_lead_status_callback(admin_upd, ctx)
        updated = self.storage.get_lead(lead["id"])
        self.assertEqual(updated["status"], "demo_scheduled")
        self.assertEqual(updated["updated_by"], "@boss")
        admin_upd.callback_query.answer.assert_awaited_once()
        admin_upd.callback_query.edit_message_text.assert_awaited_once()
        self.assertEqual(
            admin_upd.callback_query.edit_message_text.await_args.kwargs["parse_mode"],
            ParseMode.HTML,
        )


class HandlersBriefFlowTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)
        self.cfg = _make_config(self.tmp_path)
        self.storage = LeadStorage(self.cfg.db_path)
        self.storage.set_user_lang(7001, "en", username="prospect", full_name="John Doe")

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    async def test_e2e_6_step_brief_flow_with_typed_contact(self) -> None:
        ctx = _make_context(self.cfg, self.storage)

        # Entry
        upd_entry = _make_update(
            user_id=7001,
            username="prospect",
            first_name="John",
            last_name="Doe",
            chat_id=7001,
            text=i18n.t("en", "btn_demo"),
        )
        state = await handlers.brief_entry(upd_entry, ctx)
        self.assertEqual(state, handlers.BRIEF_TASK_TYPE)
        upd_entry.effective_message.reply_text.assert_awaited_once()

        # Step 1: Task type
        upd_task = _make_update(
            user_id=7001,
            username="prospect",
            first_name="John",
            last_name="Doe",
            chat_id=7001,
            callback_data=f"{handlers.CB_TASK_PREFIX}new_fast",
        )
        state = await handlers.brief_handle_task(upd_task, ctx)
        self.assertEqual(state, handlers.BRIEF_CHANNELS)

        # Step 2: Channels
        upd_ch = _make_update(
            user_id=7001,
            username="prospect",
            first_name="John",
            last_name="Doe",
            chat_id=7001,
            callback_data=f"{handlers.CB_CHANNELS_PREFIX}3_5",
        )
        state = await handlers.brief_handle_channels(upd_ch, ctx)
        self.assertEqual(state, handlers.BRIEF_FEATURES)

        # Step 3: Feature toggle on -> toggle off -> toggle another -> done
        upd_f1_on = _make_update(
            user_id=7001,
            chat_id=7001,
            callback_data=f"{handlers.CB_FEAT_PREFIX}graphics",
        )
        state = await handlers.brief_handle_feature_toggle(upd_f1_on, ctx)
        self.assertEqual(state, handlers.BRIEF_FEATURES)
        self.assertEqual(ctx.user_data["brief"]["feature_keys"], ["graphics"])

        upd_f1_off = _make_update(
            user_id=7001,
            chat_id=7001,
            callback_data=f"{handlers.CB_FEAT_PREFIX}graphics",
        )
        state = await handlers.brief_handle_feature_toggle(upd_f1_off, ctx)
        self.assertEqual(state, handlers.BRIEF_FEATURES)
        self.assertEqual(ctx.user_data["brief"]["feature_keys"], [])

        upd_f2_on = _make_update(
            user_id=7001,
            chat_id=7001,
            callback_data=f"{handlers.CB_FEAT_PREFIX}managed_ops",
        )
        state = await handlers.brief_handle_feature_toggle(upd_f2_on, ctx)
        self.assertEqual(state, handlers.BRIEF_FEATURES)
        self.assertEqual(ctx.user_data["brief"]["feature_keys"], ["managed_ops"])

        upd_feat_done = _make_update(
            user_id=7001,
            chat_id=7001,
            callback_data=handlers.CB_FEAT_DONE,
        )
        state = await handlers.brief_handle_features_done(upd_feat_done, ctx)
        self.assertEqual(state, handlers.BRIEF_DESC)

        # Step 4: Description text
        upd_desc = _make_update(
            user_id=7001,
            chat_id=7001,
            text="Launching 4 FAST channels in Q1, SRT output.",
        )
        state = await handlers.brief_handle_desc_text(upd_desc, ctx)
        self.assertEqual(state, handlers.BRIEF_CONTACT)

        # Step 5: Typed text contact
        upd_contact = _make_update(
            user_id=7001,
            chat_id=7001,
            text="john@example.com",
        )
        state = await handlers.brief_handle_contact(upd_contact, ctx)
        self.assertEqual(state, handlers.BRIEF_CONFIRM)

        # Step 6: Submit
        upd_submit = _make_update(
            user_id=7001,
            username="prospect",
            first_name="John",
            last_name="Doe",
            chat_id=7001,
            callback_data=handlers.CB_SUBMIT,
        )
        with patch("bot.handlers.notify_new_lead", new_callable=AsyncMock) as mock_notify:
            end_state = await handlers.brief_handle_submit(upd_submit, ctx)

        self.assertEqual(end_state, ConversationHandler.END)
        mock_notify.assert_awaited_once()
        leads = self.storage.list_leads(limit=10)
        self.assertEqual(len(leads), 1)
        lead = leads[0]
        self.assertEqual(lead["user_id"], 7001)
        self.assertEqual(lead["lang"], "en")
        self.assertEqual(lead["task_type"], i18n.t("en", "brief_task_new_fast"))
        self.assertEqual(lead["channels_count"], i18n.t("en", "brief_ch_3_5"))
        self.assertEqual(lead["features"], i18n.t("en", "brief_feat_managed_ops"))
        self.assertEqual(
            lead["task_description"],
            "Launching 4 FAST channels in Q1, SRT output.",
        )
        self.assertEqual(lead["contact_info"], "john@example.com")
        self.assertEqual(mock_notify.await_args.args[2]["id"], lead["id"])

    async def test_e2e_6_step_brief_flow_with_telegram_contact(self) -> None:
        ctx = _make_context(self.cfg, self.storage)

        await handlers.brief_entry(
            _make_update(user_id=7001, chat_id=7001, callback_data=handlers.CB_START_BRIEF),
            ctx,
        )
        await handlers.brief_handle_task(
            _make_update(
                user_id=7001,
                chat_id=7001,
                callback_data=f"{handlers.CB_TASK_PREFIX}migration",
            ),
            ctx,
        )
        await handlers.brief_handle_channels(
            _make_update(
                user_id=7001,
                chat_id=7001,
                callback_data=f"{handlers.CB_CHANNELS_PREFIX}2",
            ),
            ctx,
        )
        await handlers.brief_handle_feature_toggle(
            _make_update(
                user_id=7001,
                chat_id=7001,
                callback_data=f"{handlers.CB_FEAT_PREFIX}ingest",
            ),
            ctx,
        )
        await handlers.brief_handle_features_done(
            _make_update(user_id=7001, chat_id=7001, callback_data=handlers.CB_FEAT_DONE),
            ctx,
        )
        await handlers.brief_handle_desc_text(
            _make_update(user_id=7001, chat_id=7001, text="Migrating 2 HD channels."),
            ctx,
        )

        tg_contact = SimpleNamespace(
            phone_number="+380501234567",
            first_name="John",
            last_name="Doe",
        )
        state = await handlers.brief_handle_contact(
            _make_update(user_id=7001, chat_id=7001, contact=tg_contact),
            ctx,
        )
        self.assertEqual(state, handlers.BRIEF_CONFIRM)

        upd_submit = _make_update(
            user_id=7001,
            username="prospect",
            first_name="John",
            last_name="Doe",
            chat_id=7001,
            callback_data=handlers.CB_SUBMIT,
        )
        with patch("bot.handlers.notify_new_lead", new_callable=AsyncMock) as mock_notify:
            end_state = await handlers.brief_handle_submit(upd_submit, ctx)

        self.assertEqual(end_state, ConversationHandler.END)
        mock_notify.assert_awaited_once()
        leads = self.storage.list_leads(limit=10)
        self.assertEqual(len(leads), 1)
        self.assertEqual(leads[0]["contact_info"], "+380501234567 (John Doe)")

    async def test_bilingual_pdf_selection_and_cache_keys(self) -> None:
        self.cfg.pdf_path.write_bytes(b"%PDF-1.4 UA")
        self.cfg.pdf_path_en.write_bytes(b"%PDF-1.4 EN")
        ctx = _make_context(self.cfg, self.storage)

        upd_uk = _make_update(user_id=8001, chat_id=8001)
        sent_uk = MagicMock()
        sent_uk.document = SimpleNamespace(file_id="file_id_ua")
        upd_uk.effective_message.reply_document = AsyncMock(return_value=sent_uk)
        await handlers.send_pdf_deck(upd_uk, ctx, "uk")
        self.assertEqual(upd_uk.effective_message.reply_document.await_args.kwargs["filename"], "Pulsar_Air_UA.pdf")
        self.assertEqual(ctx.bot_data["pdf_file_id:Pulsar_Air_UA.pdf"], "file_id_ua")

        upd_en = _make_update(user_id=8002, chat_id=8002)
        sent_en = MagicMock()
        sent_en.document = SimpleNamespace(file_id="file_id_en")
        upd_en.effective_message.reply_document = AsyncMock(return_value=sent_en)
        await handlers.send_pdf_deck(upd_en, ctx, "en")
        self.assertEqual(upd_en.effective_message.reply_document.await_args.kwargs["filename"], "Pulsar_Air_EN.pdf")
        self.assertEqual(ctx.bot_data["pdf_file_id:Pulsar_Air_EN.pdf"], "file_id_en")

    async def test_cmd_start_pdf_en_deep_link_sets_english(self) -> None:
        ctx = _make_context(self.cfg, self.storage)
        ctx.args = ["pdf_en"]
        upd = _make_update(user_id=9001, chat_id=9001, text="/start pdf_en")
        state = await handlers.cmd_start(upd, ctx)
        self.assertEqual(state, handlers.BRIEF_TASK_TYPE)
        self.assertEqual(self.storage.get_user_lang(9001), "en")
        self.assertEqual(ctx.user_data["lang"], "en")
        self.assertEqual(ctx.user_data["brief"]["source"], "pdf_en")

    async def test_cmd_start_deck_en_sends_pdf(self) -> None:
        self.cfg.pdf_path_en.write_bytes(b"%PDF-1.4 EN")
        ctx = _make_context(self.cfg, self.storage)
        ctx.args = ["deck_en"]
        upd = _make_update(user_id=9002, chat_id=9002, text="/start deck_en")
        sent = MagicMock()
        sent.document = SimpleNamespace(file_id="fid_deck_en")
        upd.effective_message.reply_document = AsyncMock(return_value=sent)
        state = await handlers.cmd_start(upd, ctx)
        self.assertEqual(state, ConversationHandler.END)
        self.assertEqual(self.storage.get_user_lang(9002), "en")
        upd.effective_message.reply_document.assert_awaited_once()

    async def test_back_standard_shortcut_tg_contact_and_menu_guard(self) -> None:
        ctx = _make_context(self.cfg, self.storage)
        self.storage.set_user_lang(9100, "uk")
        await handlers.brief_entry(_make_update(user_id=9100, username="tv_ceo", chat_id=9100), ctx)
        await handlers.brief_handle_task(
            _make_update(user_id=9100, username="tv_ceo", chat_id=9100, callback_data="brief_task:new_fast"),
            ctx,
        )
        # Back from channels -> task
        st = await handlers.brief_handle_back_channels(
            _make_update(user_id=9100, username="tv_ceo", chat_id=9100, callback_data=handlers.CB_BACK),
            ctx,
        )
        self.assertEqual(st, handlers.BRIEF_TASK_TYPE)
        await handlers.brief_handle_channels(
            _make_update(user_id=9100, username="tv_ceo", chat_id=9100, callback_data="brief_ch:3_5"),
            ctx,
        )
        # Standard Turnkey shortcut -> desc
        st = await handlers.brief_handle_features_standard(
            _make_update(user_id=9100, username="tv_ceo", chat_id=9100, callback_data=handlers.CB_FEAT_STANDARD),
            ctx,
        )
        self.assertEqual(st, handlers.BRIEF_DESC)
        self.assertEqual(
            ctx.user_data["brief"]["custom_features_text"],
            i18n.t("uk", "brief_feat_standard_value"),
        )
        # Skip desc -> contact
        st = await handlers.brief_handle_desc_skip(
            _make_update(user_id=9100, username="tv_ceo", chat_id=9100, callback_data=handlers.CB_SKIP_DESC),
            ctx,
        )
        self.assertEqual(st, handlers.BRIEF_CONTACT)
        # 1-tap Telegram @username button
        tg_btn_text = i18n.t("uk", "brief_use_tg_btn", username="tv_ceo")
        st = await handlers.brief_handle_contact(
            _make_update(user_id=9100, username="tv_ceo", chat_id=9100, text=tg_btn_text),
            ctx,
        )
        self.assertEqual(st, handlers.BRIEF_CONFIRM)
        self.assertEqual(ctx.user_data["brief"]["contact"], "@tv_ceo")

        # Menu-button guard during BRIEF_DESC must escape instead of saving label
        await handlers.brief_entry(_make_update(user_id=9101, chat_id=9101), ctx)
        ctx.user_data["brief"]["task_type_key"] = "consult"
        upd_menu = _make_update(user_id=9101, chat_id=9101, text=i18n.t("uk", "btn_pricing"))
        escaped_state = await handlers.brief_handle_desc_text(upd_menu, ctx)
        self.assertEqual(escaped_state, ConversationHandler.END)
        self.assertNotIn("brief", ctx.user_data)

    async def test_quick_ask_flow_saves_source_and_notifies(self) -> None:
        ctx = _make_context(self.cfg, self.storage)
        self.storage.set_user_lang(9200, "en")
        st = await handlers.quick_ask_entry(
            _make_update(user_id=9200, username="cto_user", chat_id=9200), ctx
        )
        self.assertEqual(st, handlers.ASK_QUESTION)
        st = await handlers.quick_ask_handle_question(
            _make_update(user_id=9200, username="cto_user", chat_id=9200, text="Do you support SRT caller?"),
            ctx,
        )
        self.assertEqual(st, handlers.ASK_CONTACT)
        with patch("bot.handlers.notify_new_lead", new_callable=AsyncMock) as mock_notify:
            end_st = await handlers.quick_ask_handle_contact(
                _make_update(user_id=9200, username="cto_user", chat_id=9200, text="cto@example.com"),
                ctx,
            )
        self.assertEqual(end_st, ConversationHandler.END)
        mock_notify.assert_awaited_once()
        leads = self.storage.list_leads(limit=5, status="new")
        self.assertEqual(len(leads), 1)
        self.assertEqual(leads[0]["source"], "quick_ask")
        self.assertEqual(leads[0]["task_description"], "Do you support SRT caller?")

    def test_storage_migrates_legacy_db_missing_source_and_admin_high_value(self) -> None:
        import sqlite3
        with tempfile.TemporaryDirectory() as tmp:
            legacy_db = Path(tmp) / "legacy.db"
            conn = sqlite3.connect(str(legacy_db))
            conn.execute(
                """
                CREATE TABLE leads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    username TEXT,
                    full_name TEXT,
                    lang TEXT NOT NULL,
                    task_type TEXT NOT NULL,
                    channels_count TEXT NOT NULL,
                    features TEXT NOT NULL,
                    task_description TEXT NOT NULL,
                    contact_info TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'new',
                    updated_by TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.commit()
            conn.close()

            migrated = LeadStorage(legacy_db)
            lead = migrated.create_lead(
                user_id=1,
                username="boss",
                full_name="Boss",
                lang="uk",
                task_type="Launch",
                channels_count="6+",
                features="All",
                task_description="Test",
                contact_info="@boss",
                source="calc",
            )
            self.assertEqual(lead["source"], "calc")
            card = admin.format_lead_card(lead)
            self.assertIn("HIGH VALUE", card)
            self.assertIn("Калькулятор", card)
            kb = admin.lead_status_keyboard(lead["id"], "new", username="boss")
            self.assertEqual(kb.inline_keyboard[0][0].url, "https://t.me/boss")


if __name__ == "__main__":
    unittest.main()
