import html
import tempfile

from aiogram import F, Router
from aiogram.types import Message, reaction_type_emoji

from core.app import bot
from core.constants import REPLY_CHUNK_LIMIT
from utils import stt_utils
from utils.db_utils import update_message_text
from utils.logging_utils import log_message, log_error
from utils.text_utils import split_long_text

voice_router = Router()


async def reply_transcript(message: Message, stt_response: str | None) -> None:
    if stt_response:
        log_message(request_type='stt_request', message=message, stt_response=stt_response)
        # Put the transcript where the history keeps text, so /summary sees it
        try:
            await update_message_text(message.chat.id, message.message_id, stt_response)
        except Exception as e:
            log_error(request_type='stt_request', message=message, error=e)
        # Escape first: HTML entities make the text longer, so the chunks
        # must be measured after escaping to stay under Telegram's limit.
        escaped = html.escape(stt_response)
        # <blockquote expandable> — сворачиваемая цитата (Bot API 7.3+)
        for chunk in split_long_text(escaped, REPLY_CHUNK_LIMIT):
            await message.reply(
                f"<blockquote expandable>{chunk}</blockquote>",
                parse_mode="HTML",
            )
    else:
        log_message(request_type='stt_request', message=message, stt_response='')
        await message.react([reaction_type_emoji.ReactionTypeEmoji(emoji="🙉")])


@voice_router.message(F.content_type == "voice")
async def voice_handler(message: Message):
    voice = message.voice
    file = await bot.get_file(voice.file_id)

    with tempfile.NamedTemporaryFile(suffix=".ogg") as tmp:
        await bot.download_file(file.file_path, destination=tmp.name)
        stt_response = await stt_utils.stt(tmp.name)
        await reply_transcript(message, stt_response)


@voice_router.message(F.content_type == "video_note")
async def video_note_handler(message: Message):
    video_note = message.video_note
    file = await bot.get_file(video_note.file_id)

    with tempfile.NamedTemporaryFile(suffix=".mp4") as tmp:
        await bot.download_file(file.file_path, destination=tmp.name)
        stt_response = await stt_utils.stt_from_video(tmp.name)
        await reply_transcript(message, stt_response)
