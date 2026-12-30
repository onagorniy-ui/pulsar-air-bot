from __future__ import annotations

import logging
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

logger = logging.getLogger("pulsar_air_bot.config")

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

DEFAULT_CONTACT_NAME = "Олег Нагорний"
DEFAULT_CONTACT_PHONE = "+380 50 441 26 39"
DEFAULT_CONTACT_EMAIL = "o.nagorniy@gmail.com"


@dataclass
class BotConfig:
    """Конфігурація Telegram-бота Pulsar Air."""

    bot_token: str
    admin_group_chat_id: int | None
    admin_user_ids: tuple[int, ...]
    contact_name: str
    contact_phone: str
    contact_email: str
    pdf_path: Path
    pdf_path_en: Path
    db_path: Path


def parse_env_lines(text: str) -> dict[str, str]:
    """Простий парсер .env-файлу (fallback без python-dotenv)."""
    parsed: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if not key:
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]
        elif " #" in val:
            val = val.split(" #", 1)[0].rstrip()
        parsed[key] = val
    return parsed


def load_env_file(env_path: Path = ENV_FILE) -> None:
    """Підвантажує змінні з .env через python-dotenv або вбудований парсер."""
    if not env_path.is_file():
        return
    try:
        from dotenv import load_dotenv  # type: ignore

        load_dotenv(dotenv_path=env_path, override=False)
        return
    except ImportError:
        pass

    try:
        content = env_path.read_text(encoding="utf-8")
    except OSError as exc:
        logger.warning("Не вдалося прочитати %s: %s", env_path, exc)
        return

    for key, val in parse_env_lines(content).items():
        os.environ.setdefault(key, val)


def parse_admin_user_ids(raw: str) -> tuple[int, ...]:
    """Парсить список ID адміністраторів через кому або пробіл зі збереженням порядку."""
    stripped = (raw or "").strip()
    if not stripped:
        return ()

    result: list[int] = []
    seen: set[int] = set()
    for token in re.split(r"[\s,]+", stripped):
        if not token:
            continue
        try:
            uid = int(token)
        except ValueError as exc:
            raise RuntimeError(
                f"ADMIN_USER_IDS містить некоректний ID: {token!r}"
            ) from exc
        if uid not in seen:
            seen.add(uid)
            result.append(uid)
    return tuple(result)


def load_config(env_path: Path = ENV_FILE) -> BotConfig:
    """Читає та валідує конфігурацію бота з .env та змінних середовища."""
    load_env_file(env_path)

    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "Не задано TELEGRAM_BOT_TOKEN. Додайте його у .env або змінні середовища."
        )

    raw_group_id = os.environ.get("ADMIN_GROUP_CHAT_ID", "").strip()
    admin_group_chat_id: Optional[int] = None
    if raw_group_id:
        try:
            admin_group_chat_id = int(raw_group_id)
        except ValueError as exc:
            raise RuntimeError(
                f"ADMIN_GROUP_CHAT_ID має бути цілим числом, отримано: {raw_group_id!r}"
            ) from exc

    admin_user_ids: Tuple[int, ...] = parse_admin_user_ids(
        os.environ.get("ADMIN_USER_IDS", "")
    )

    if admin_group_chat_id is None and not admin_user_ids:
        logger.warning(
            "Не задано ні ADMIN_GROUP_CHAT_ID, ні ADMIN_USER_IDS. "
            "Бот запущено у режимі початкового налаштування (/chatid)."
        )

    contact_name = os.environ.get("CONTACT_NAME", "").strip() or DEFAULT_CONTACT_NAME
    contact_phone = os.environ.get("CONTACT_PHONE", "").strip() or DEFAULT_CONTACT_PHONE
    contact_email = os.environ.get("CONTACT_EMAIL", "").strip() or DEFAULT_CONTACT_EMAIL

    raw_pdf_path = os.environ.get("PDF_PATH", "").strip()
    pdf_path = (
        Path(raw_pdf_path).expanduser()
        if raw_pdf_path
        else (BASE_DIR / "assets" / "Pulsar_Air_UA.pdf")
    )

    raw_pdf_path_en = os.environ.get("PDF_PATH_EN", "").strip()
    pdf_path_en = (
        Path(raw_pdf_path_en).expanduser()
        if raw_pdf_path_en
        else (BASE_DIR / "assets" / "Pulsar_Air_EN.pdf")
    )

    raw_db_path = os.environ.get("DB_PATH", "").strip()
    db_path = (
        Path(raw_db_path).expanduser()
        if raw_db_path
        else (BASE_DIR / "data" / "pulsar_leads.db")
    )

    return BotConfig(
        bot_token=token,
        admin_group_chat_id=admin_group_chat_id,
        admin_user_ids=admin_user_ids,
        contact_name=contact_name,
        contact_phone=contact_phone,
        contact_email=contact_email,
        pdf_path=pdf_path,
        pdf_path_en=pdf_path_en,
        db_path=db_path,
    )


def parse_meminfo_text(text: str) -> dict[str, int]:
    """Парсить /proc/meminfo і повертає значення у КБ."""
    metrics: dict[str, int] = {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, rest = line.split(":", 1)
        match = re.search(r"(\d+)", rest)
        if match:
            metrics[key.strip()] = int(match.group(1))
    if "MemAvailable" not in metrics and "MemFree" in metrics:
        metrics["MemAvailable"] = metrics["MemFree"]
    return {
        "MemTotal": metrics.get("MemTotal", 0),
        "MemAvailable": metrics.get("MemAvailable", 0),
        "SwapTotal": metrics.get("SwapTotal", 0),
        "SwapFree": metrics.get("SwapFree", 0),
    }


def read_linux_meminfo(path: Path = Path("/proc/meminfo")) -> dict[str, int] | None:
    """Читає стан RAM і Swap з /proc/meminfo на Linux (без зовнішніх бібліотек)."""
    if not path.is_file():
        return None
    try:
        return parse_meminfo_text(path.read_text(encoding="utf-8"))
    except OSError:
        return None


def split_message(text: str, max_len: int = 4000) -> list[str]:
    """Розбиває довгий текст на частини в межах ліміту Telegram (4096 символів)."""
    if len(text) <= max_len:
        return [text]
    chunks: list[str] = []
    current_lines: list[str] = []
    current_len = 0
    for line in text.splitlines(keepends=True):
        if len(line) > max_len:
            if current_lines:
                chunks.append("".join(current_lines).rstrip("\n"))
                current_lines = []
                current_len = 0
            for start in range(0, len(line), max_len):
                chunks.append(line[start : start + max_len])
            continue
        if current_len + len(line) > max_len and current_lines:
            chunks.append("".join(current_lines).rstrip("\n"))
            current_lines = [line]
            current_len = len(line)
        else:
            current_lines.append(line)
            current_len += len(line)
    if current_lines:
        chunks.append("".join(current_lines).rstrip("\n"))
    return chunks or [text[:max_len]]
