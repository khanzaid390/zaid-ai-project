
# WhatsApp AI Reply Assistant

An AI-powered WhatsApp reply assistant built with Python, Playwright, and Google's Gemini API. It monitors a selected WhatsApp Web conversation, generates context-aware reply suggestions, and allows the user to review, edit, approve, or reject each response before sending.

## Features

- Automated WhatsApp Web interaction using Playwright.
- Detection of newly received messages.
- AI-generated replies using Google Gemini.
- Recent conversation context for relevant responses.
- Tkinter approval window.
- Edit, approve, and reject options.
- Human approval required before sending messages.
- Persistent browser session for login.

## Tech Stack

- Python
- Playwright
- Google Gemini API
- Tkinter
- python-dotenv

## Project Workflow

1. Open WhatsApp Web using Playwright.
2. Select a WhatsApp conversation.
3. Monitor the conversation for new incoming messages.
4. Send the message and recent context to Gemini.
5. Display the generated response in an approval window.
6. Allow the user to edit, approve, or reject the response.
7. Send the response only after approval.

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd WhatsApp-AI-Reply-Assistant
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Install Playwright Chromium

```bash
python -m playwright install chromium
```

### 4. Configure the API key

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Never upload your `.env` file or share your API key.

### 5. Run the project

```bash
python whatsapp_ai_assistant.py
```

## Requirements

- Python 3.15 or newer (verify compatibility with your installed packages).
- Google Gemini API key.
- WhatsApp account.
- Internet connection.
- Chromium installed through Playwright.

## Important Limitations

- This is an educational prototype, not a production-ready WhatsApp integration.
- It uses WhatsApp Web browser automation rather than the official WhatsApp Business Platform.
- WhatsApp Web interface changes may break selectors.
- The browser profile contains sensitive login information and must not be shared.
- Use responsibly and obtain appropriate consent when handling other people's messages.

## Future Improvements

- Better message deduplication and error recovery.
- Improved conversation context management.
- Official WhatsApp Business Cloud API integration.
- Multi-user support.
- Business-specific knowledge bases.
- Web dashboard and analytics.

## Author

Zaid Khan

## Disclaimer

This project is independently developed for learning and demonstration purposes. It is not affiliated with or endorsed by WhatsApp or Google.
