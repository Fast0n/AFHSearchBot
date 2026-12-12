# Android File Host Search Bot
[![Donate](https://img.shields.io/badge/Donate-PayPal-blue?style=flat-square)](https://paypal.me/fast0n) [![License](https://img.shields.io/github/license/Fast0n/AFHSearchBot)](https://github.com/Fast0n/AFHSearchBot/blob/master/LICENSE) 

<img src='img/logo.png' alt='AFHSearchBot' height='150' />

Semplice Bot Telegram per la ricerca di file/dispositivi/sviluppatori su Android File Host.

<a href='https://t.me/AFHSearchBot'><img src='img/telegram_badge.png' alt='Available on Telegram' height='60' /></a>

------------------------------------------------------------------------------------

This bot is realized with [AFHSearch-api](https://github.com/fast0n/afhsearch-api).

This is an unofficial bot developed to learn. Android File Host is not responsible in any way.

This program comes with ABSOLUTELY NO WARRANTY.
This is free software, and you are welcome to redistribute it.
## Installazione

Requisiti: Python 3.8–3.12 (python-telegram-bot 13 non supporta Python 3.13).

```bash
git clone https://github.com/Fast0n/AFHSearchBot.git
cd AFHSearchBot
pip install -r requirements.txt
cp settings_dist.py settings.py   # token del bot e URL di afhsearch-api
python3 AFHSearchBot.py
```

Comandi: `/find` (scegli quanti risultati), `/direct` (primi 5 risultati), `/dona`.
