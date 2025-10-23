"""Tests for Telegram bot adapter."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.adapters.telegram_bot import TelegramBotAdapter


@pytest.fixture
def mock_token():
    """Mock Telegram bot token."""
    return "123456789:ABCDEFGHIJKLMNOPQRSTUVWXYZ"


@pytest.fixture
def bot_adapter(mock_token):
    """Create a TelegramBotAdapter instance for testing."""
    return TelegramBotAdapter(mock_token)


@pytest.mark.asyncio
async def test_bot_initialization(mock_token):
    """Test bot initialization."""
    with patch("app.adapters.telegram_bot.Application") as mock_app_class:
        mock_app = AsyncMock()
        mock_app_class.builder.return_value.token.return_value.build.return_value = (
            mock_app
        )
        mock_app.bot = MagicMock()
        mock_app.bot.username = "test_bot"

        adapter = TelegramBotAdapter(mock_token)
        await adapter.initialize()

        assert adapter.application is not None
        assert adapter.bot is not None
        assert adapter.bot.username == "test_bot"


@pytest.mark.asyncio
async def test_bot_initialization_without_token():
    """Test bot initialization fails without token."""
    with pytest.raises(ValueError, match="Telegram bot token is required"):
        adapter = TelegramBotAdapter("")
        await adapter.initialize()


@pytest.mark.asyncio
async def test_start_command_handler():
    """Test /start command handler."""
    # Mock update and context
    update = MagicMock()
    update.effective_user.id = 12345
    update.effective_user.username = "testuser"
    update.effective_user.first_name = "Test"
    update.message.reply_text = AsyncMock()

    context = MagicMock()

    adapter = TelegramBotAdapter("mock_token")

    # Call the handler
    await adapter.start_command(update, context)

    # Verify reply was sent
    update.message.reply_text.assert_called_once()
    reply_text = update.message.reply_text.call_args[0][0]

    # Check that the reply contains expected content
    assert "Hola Test" in reply_text
    assert "Welcome to AI Language Tutor" in reply_text
    assert "/start" in reply_text
    assert "/help" in reply_text
    assert "/status" in reply_text


@pytest.mark.asyncio
async def test_help_command_handler():
    """Test /help command handler."""
    update = MagicMock()
    update.message.reply_text = AsyncMock()
    context = MagicMock()

    adapter = TelegramBotAdapter("mock_token")

    # Call the handler
    await adapter.help_command(update, context)

    # Verify reply was sent
    update.message.reply_text.assert_called_once()
    reply_text = update.message.reply_text.call_args[0][0]

    # Check that the reply contains expected content
    assert "AI Language Tutor Help" in reply_text
    assert "/start" in reply_text
    assert "/help" in reply_text
    assert "/status" in reply_text
    assert "Interactive lessons" in reply_text


@pytest.mark.asyncio
async def test_status_command_handler():
    """Test /status command handler."""
    update = MagicMock()
    update.message.reply_text = AsyncMock()
    context = MagicMock()

    adapter = TelegramBotAdapter("mock_token")

    # Call the handler
    await adapter.status_command(update, context)

    # Verify reply was sent
    update.message.reply_text.assert_called_once()
    reply_text = update.message.reply_text.call_args[0][0]

    # Check that the reply contains expected content
    assert "Bot Status: Online" in reply_text
    assert "Environment:" in reply_text
    assert "Debug Mode:" in reply_text
    assert "Languages:" in reply_text


@pytest.mark.asyncio
async def test_echo_message_handler():
    """Test echo message handler."""
    update = MagicMock()
    update.message.text = "Hello, bot!"
    update.effective_user.id = 12345
    update.effective_user.first_name = "Test"
    update.message.reply_text = AsyncMock()

    context = MagicMock()

    adapter = TelegramBotAdapter("mock_token")

    # Call the handler
    await adapter.echo_message(update, context)

    # Verify reply was sent
    update.message.reply_text.assert_called_once()
    reply_text = update.message.reply_text.call_args[0][0]

    # Check that the reply contains expected content
    assert "Echo: Hello, bot!" in reply_text
    assert "From: Test" in reply_text
    assert "User ID: 12345" in reply_text
    assert "Message length: 11 characters" in reply_text


@pytest.mark.asyncio
async def test_start_polling_without_initialization():
    """Test that start_polling fails without initialization."""
    adapter = TelegramBotAdapter("mock_token")

    with pytest.raises(RuntimeError, match="Bot not initialized"):
        await adapter.start_polling()
