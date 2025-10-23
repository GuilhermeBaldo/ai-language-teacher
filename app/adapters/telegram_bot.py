"""Telegram bot adapter for AI Language Tutor."""

import asyncio

import structlog
from telegram import Bot, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from app.config import settings

logger = structlog.get_logger()


class TelegramBotAdapter:
    """Telegram bot adapter for handling user interactions."""

    def __init__(self, token: str):
        """Initialize the Telegram bot adapter."""
        self.token = token
        self.application: Application | None = None
        self.bot: Bot | None = None

    async def initialize(self):
        """Initialize the bot application."""
        if not self.token:
            raise ValueError("Telegram bot token is required")

        self.application = Application.builder().token(self.token).build()
        self.bot = self.application.bot

        # Register handlers
        self._register_handlers()

        logger.info("Telegram bot initialized", bot_username=self.bot.username)

    def _register_handlers(self):
        """Register command and message handlers."""
        if not self.application:
            return

        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("status", self.status_command))

        # Message handler for echo functionality
        self.application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.echo_message)
        )

        logger.info("Telegram bot handlers registered")

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command."""
        user = update.effective_user
        logger.info("User started bot", user_id=user.id, username=user.username)

        welcome_message = (
            f"¡Hola {user.first_name}! 👋\n\n"
            "Welcome to AI Language Tutor! I'm here to help you learn Spanish and Russian.\n\n"
            "Available commands:\n"
            "/start - Start the bot\n"
            "/help - Show help information\n"
            "/status - Check bot status\n\n"
            "Just send me a message and I'll echo it back for now! 🎯"
        )

        await update.message.reply_text(welcome_message)

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command."""
        help_message = (
            "🤖 AI Language Tutor Help\n\n"
            "I'm your personal AI language learning assistant!\n\n"
            "Commands:\n"
            "• /start - Start learning\n"
            "• /help - Show this help\n"
            "• /status - Check my status\n\n"
            "Features coming soon:\n"
            "• Interactive lessons\n"
            "• Translation exercises\n"
            "• Vocabulary drills\n"
            "• Progress tracking\n\n"
            "For now, I'll echo your messages back to you! 😊"
        )

        await update.message.reply_text(help_message)

    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command."""
        status_message = (
            "🟢 Bot Status: Online\n"
            f"📊 Environment: {settings.environment}\n"
            f"🔧 Debug Mode: {'On' if settings.debug else 'Off'}\n"
            f"🌍 Languages: {'Spanish, Russian' if settings.es_enabled and settings.ru_enabled else 'Spanish' if settings.es_enabled else 'Russian' if settings.ru_enabled else 'None'}\n"
            f"🔄 SRS: {'Enabled' if settings.srs_enabled else 'Disabled'}\n"
            f"🎵 TTS: {'Enabled' if settings.tts_enabled else 'Disabled'}"
        )

        await update.message.reply_text(status_message)

    async def echo_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Echo user messages back (placeholder functionality)."""
        user_message = update.message.text
        user = update.effective_user

        logger.info(
            "Received message",
            user_id=user.id,
            username=user.username,
            message_length=len(user_message),
        )

        # Simple echo with some context
        echo_response = (
            f"🔄 Echo: {user_message}\n\n"
            f"👤 From: {user.first_name}\n"
            f"🆔 User ID: {user.id}\n"
            f"📝 Message length: {len(user_message)} characters"
        )

        await update.message.reply_text(echo_response)

    async def start_polling(self):
        """Start the bot in polling mode."""
        if not self.application:
            raise RuntimeError("Bot not initialized. Call initialize() first.")

        logger.info("Starting Telegram bot polling")
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()

    async def stop(self):
        """Stop the bot."""
        if self.application:
            logger.info("Stopping Telegram bot")
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()


# Global bot instance
bot_adapter: TelegramBotAdapter | None = None


async def get_bot() -> TelegramBotAdapter:
    """Get the global bot instance."""
    global bot_adapter
    if not bot_adapter:
        if not settings.telegram_bot_token:
            raise ValueError("Telegram bot token not configured")
        bot_adapter = TelegramBotAdapter(settings.telegram_bot_token)
        await bot_adapter.initialize()
    return bot_adapter


async def start_bot():
    """Start the bot in polling mode."""
    bot = await get_bot()
    await bot.start_polling()


if __name__ == "__main__":
    # For testing the bot directly
    async def main():
        if not settings.telegram_bot_token:
            logger.error("TELEGRAM_BOT_TOKEN not set in environment")
            return

        bot = TelegramBotAdapter(settings.telegram_bot_token)
        await bot.initialize()

        try:
            await bot.start_polling()
            # Keep the bot running
            await asyncio.Event().wait()
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
        finally:
            await bot.stop()

    asyncio.run(main())
