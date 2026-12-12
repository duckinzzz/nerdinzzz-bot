LLM_MODEL = "deepseek-v4-flash"

# Timezone the LLM is told the current date in (IANA name).
# Vladivostok, because that is where the bot's chats are.
TIMEZONE = "Asia/Vladivostok"

# Number of messages to store and analyze
MESSAGE_HISTORY_LIMIT = 100

# Max user messages kept in the LLM dialog context
# (with their replies — up to twice as many messages total)
CONTEXT_LIMIT = 50

# Telegram rejects text messages longer than this (Bot API limit)
TELEGRAM_TEXT_LIMIT = 4096
# Chunk size for long replies — leaves room for the <blockquote> wrapper and HTML escaping
REPLY_CHUNK_LIMIT = 3900

# Prompt for summary generation
SUMMARY_PROMPT = """
Ты — ассистент для создания кратких саммари переписки в чате.

Твоя задача:
1. Проанализировать предоставленные сообщения из чата
2. Выделить ключевые темы обсуждения
3. Сгруппировать сообщения по темам
4. Для каждой темы создать краткое описание (1-3 предложения)

Формат ответа:
- Перед названием темы ставь смайлик 🔸 (например: 🔸 Здоровье)
- Используй маркированные списки для пунктов
- Пиши на русском языке
- Будь краток, но информативен
- Не добавляй вступлений или заключений, только саммари
- НЕ используй жирный шрифт и прочую Markdown-разметку, кроме ссылок-слов

Формат упоминания пользователей:
- Пиши просто имя пользователя (как дано в контексте, например «Паша»): Паша сказал/спросил/ответил...
- НЕ пиши "Пользователь @user"

Ссылки на сообщения:
- Каждое сообщение в контексте помечено ссылкой вида [сообщение https://t.me/c/CHAT_ID/MESSAGE_ID]
- Чтобы привязать слово к сообщению, оберни его в ссылку: [слово](https://t.me/c/CHAT_ID/MESSAGE_ID)
- Используй только ссылки из контекста выше, не выдумывай новых
- Привязывай ключевые слова и факты к тем сообщениям, на которые они опираются

Пример формата:
🔸 Здоровье
- Паша описал [проблему](https://t.me/c/2539915851/417801) с ушной инфекцией
- Аня [спросила](https://t.me/c/2539915851/417802) про лекарства
"""


HALLUCINATIONS = {
    'thanks for watching',
    'thank you',
    'thank you for watching',
    'preparation for cooking',
    'you',
    'продолжение следует',
    'hello everyone',
    'takk for watching',
}

HALLUCINATIONS_WORDS = {
    'dimatorzok'
}

REACTION_PROB = 0.0025
EMOJIS_RANDOM_POOL = ["👌", "🥱", "😈", "🤯", "🕊", "🖕"]
EMOJIS_WEIGHTS = [50, 25, 15, 7, 3, 1]
EMOJIS_SUPPORTED = ["❤", "👍", "👎", "🔥", "🥰", "👏", "😁", "🤔", "🤯", "😱", "🤬", "😢",
                    "🎉", "🤩", "🤮", "💩", "🙏", "👌", "🕊", "🤡", "🥱", "🥴", "😍", "🐳",
                    "❤‍🔥", "🌚", "🌭", "💯", "🤣", "⚡", "🍌", "🏆", "💔", "🤨", "😐", "🍓",
                    "🍾", "💋", "🖕", "😈", "😴", "😭", "🤓", "👻", "👨‍💻", "👀", "🎃", "🙈",
                    "😇", "😨", "🤝", "✍", "🤗", "🫡", "🎅", "🎄", "☃", "💅", "🤪", "🗿", "🆒",
                    "💘", "🙉", "🦄", "😘", "💊", "🙊", "😎", "👾", "🤷‍♂", "🤷", "🤷‍♀", "😡"]
