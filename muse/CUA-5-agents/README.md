# OWL Assistant

OWL Assistant is a versatile AI-powered assistant that can be run in three different modes: Slack bot, Speech-to-Text interaction, or Command Line Agent. This project uses various AI models and tools to provide intelligent responses and perform tasks.

## Prerequisites

- Python 3.8 or higher
- UV package manager
- Slack App (for slack_bot.py)
- OpenAI API key
- Google API key (for some features)
- Microphone (for speech recognition features)

## Installation

1. First, install UV if you haven't already:
```bash
pip install uv
```

2. Create and activate a virtual environment:
```bash
uv venv
source .venv/bin/activate  # On Unix/macOS
# OR
.venv\Scripts\activate  # On Windows
```

3. Install dependencies:
```bash
uv pip install -r requirements.txt
uv pip install browser-use>=0.1.40 --no-deps
playwright install
```

## Environment Setup

Create a `.env` file in the root directory with the following variables:

```env
# Required for all modes
OPENAI_API_KEY=your_openai_api_key

# Required for Slack bot
SLACK_BOT_TOKEN=your_slack_bot_token
SLACK_APP_TOKEN=your_slack_app_token
SLACK_SIGNING_SECRET=your_slack_signing_secret

# Required for some features
GOOGLE_API_KEY=your_google_api_key
```

## Running the Applications

### 1. Slack Bot (slack_bot.py)

This mode runs the OWL Assistant as a Slack bot that can interact with users in channels and threads.

```bash
uv run slack_bot.py
```

The bot will:
- Start in Socket Mode
- Listen for messages and mentions
- Respond to user queries
- Handle commands like `/echo`

### 2. Speech-to-Text Mode (run_with_stt.py)

This mode allows you to interact with the assistant using voice commands and get responses both in text and speech.

```bash
uv run run_with_stt.py
```

Features:
- Voice input through microphone
- Text-to-speech responses
- Meal planning capabilities
- Email integration
- Browser automation

### 3. Command Line Agent (run_agent.py)

This mode provides a voice-interactive command line interface with multilingual support.

```bash
uv run run_agent.py
```

Features:
- Voice input/output
- Multiple language support
- Educational tools
- Travel planning
- Email integration
- RSVP management

## Dependencies
