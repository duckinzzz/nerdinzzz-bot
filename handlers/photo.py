import asyncio

from aiogram import F, Router
from aiogram.types import Message, PhotoSize

from aiogram.exceptions import TelegramBadRequest

from core.config import BOT_USERNAME
from core.constants import CONTEXT_LIMIT
from utils.db_utils import save_context_message, trim_context
from utils.llm_utils import get_ocr_response
from utils.logging_utils import log_message, log_error

photo_router = Router()

album_buffer: dict[str, list[Message]] = {}

MAX_IMAGES_PER_REQUEST = 5
MAX_BASE64_MB = 4
MAX_IMAGE_RESOLUTION_MP = 33


class PhotoValidationError(Exception):
    pass


def get_largest_photo(message: Message) -> PhotoSize:
    if not message.photo:
        raise ValueError("Сообщение не содержит фото")
    return message.photo[-1]


def validate_photo_limits(photo: PhotoSize) -> None:
    errors = []

    if photo.file_size and photo.file_size > MAX_BASE64_MB * 1024 * 1024:
        errors.append(f"размер > {MAX_BASE64_MB} МБ")

    if (photo.width * photo.height) / 1_000_000 > MAX_IMAGE_RESOLUTION_MP:
        errors.append(f"разрешение > {MAX_IMAGE_RESOLUTION_MP} МП")

    if errors:
        raise PhotoValidationError("❌ Изображение превышает лимиты:\n- " + "\n- ".join(errors))


async def send_response(message: Message, text: str) -> None:
    try:
        if message.chat.type in ("group", "supergroup"):
            await message.reply(text, parse_mode="Markdown")
        else:
            await message.answer(text, parse_mode="Markdown")
    except TelegramBadRequest:
        # Fallback to plain text if Markdown parsing fails
        if message.chat.type in ("group", "supergroup"):
            await message.reply(text)
        else:
            await message.answer(text)


async def process_single_photo(message: Message) -> None:
    try:
        photo = get_largest_photo(message)
        validate_photo_limits(photo)
    except PhotoValidationError as e:
        await send_response(message, str(e))
        return

    caption = message.caption or ""
    caption = caption.replace(f"@{BOT_USERNAME}", "").strip()
    response = await get_ocr_response(caption, [photo])

    log_message(message=message,
                request_type='process_image',
                amount=1,
                caption=caption,
                ocr_response=response)
    await send_response(message, response)

    chat_id = message.chat.id
    speaker = message.from_user.first_name if message.from_user else None
    user_text = f"{speaker}: {caption or '📷 Фото'}" if speaker else (caption or "📷 Фото")
    await save_context_message(chat_id, "user", user_text)
    await save_context_message(chat_id, "assistant", response)
    await trim_context(chat_id, keep_users=CONTEXT_LIMIT)


async def process_album(messages: list[Message]) -> None:
    first_message = messages[0]

    if len(messages) > MAX_IMAGES_PER_REQUEST:
        await send_response(
            first_message,
            f"❌ Пришлите не больше {MAX_IMAGES_PER_REQUEST} изображений"
        )
        return

    for idx, msg in enumerate(messages, 1):
        try:
            photo = get_largest_photo(msg)
            validate_photo_limits(photo)
        except PhotoValidationError as e:
            error_msg = str(e).replace("Изображение", f"Изображение {idx}")
            await send_response(first_message, error_msg)
            return

    caption = first_message.caption or ""
    caption = caption.replace(f"@{BOT_USERNAME}", "").strip()
    photos = [get_largest_photo(msg) for msg in messages]

    response = await get_ocr_response(caption, photos)

    log_message(
        message=first_message,
        request_type='process_image',
        amount=len(messages),
        caption=caption,
        ocr_response=response,
    )
    await send_response(first_message, response)

    chat_id = first_message.chat.id
    speaker = first_message.from_user.first_name if first_message.from_user else None
    user_text = f"{speaker}: {caption or '📷 Фото'}" if speaker else (caption or "📷 Фото")
    await save_context_message(chat_id, "user", user_text)
    await save_context_message(chat_id, "assistant", response)
    await trim_context(chat_id, keep_users=CONTEXT_LIMIT)


@photo_router.message(F.content_type == "photo")
async def handle_photo(message: Message):
    media_id = message.media_group_id
    is_group = message.chat.type in ("group", "supergroup")
    caption = message.caption or ""

    # In groups, require a bot mention
    if is_group:
        if not caption.startswith(f"@{BOT_USERNAME}"):
            # For albums, only proceed if a previous photo already mentioned the bot
            if not media_id or media_id not in album_buffer:
                return
        # Start buffering an album once the bot is mentioned
        if media_id and media_id not in album_buffer:
            album_buffer[media_id] = []
    # In private chats, always buffer albums
    else:
        if media_id and media_id not in album_buffer:
            album_buffer[media_id] = []

    # Single photo
    if not media_id:
        await process_single_photo(message)
        return

    # Album: buffer the photo
    album_buffer[media_id].append(message)
    await asyncio.sleep(0.5)

    # Flush buffered photos once the last album message arrives
    messages = album_buffer.pop(media_id, None)
    if not messages:
        return

    await process_album(messages)
