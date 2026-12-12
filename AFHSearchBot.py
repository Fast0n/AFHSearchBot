import logging
import json
import requests

import telegram.error as tg_error
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram import (ParseMode, MessageEntity, ChatAction,
                      ReplyKeyboardMarkup, ReplyKeyboardRemove)
from telegram.ext import (CallbackQueryHandler, CommandHandler, Filters,
                          MessageHandler, Updater, ConversationHandler)

from settings import token, start_msg, typepad, type_, url_api


logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    level=logging.INFO)
logger = logging.getLogger(__name__)

NAME, ELEMENTSEARCH, RESULT = range(3)


def markup_key():

    arr = []
    for i in (range(0, len(list(range(1, 16))))):
        arr.append(str(list(range(1, 16))[i]))

    arrs = []
    while len(arr) > 4:
        pice = arr[:4]
        arrs.append(pice)
        arr = arr[4:]
    arrs.append(arr)

    return arrs


reply_keyboard = markup_key()


def start(update, context):
    """Send starting message"""
    update.message.reply_text(start_msg,  parse_mode=ParseMode.MARKDOWN)


def find(update, context):
    context.user_data['search_type'] = update.message.text
    update.message.reply_text("Cosa stai cercando?",  parse_mode=ParseMode.MARKDOWN,
                              reply_markup=ReplyKeyboardMarkup(typepad, one_time_keyboard=True, resize_keyboard=True))

    return NAME


def name(update, context):
    if update.message.text not in type_:
        update.message.reply_text("Scegli una delle opzioni della tastiera",
                                  reply_markup=ReplyKeyboardMarkup(typepad, one_time_keyboard=True, resize_keyboard=True))
        return NAME

    context.user_data['type'] = update.message.text
    update.message.reply_text(
        "Nome " + type_[update.message.text], reply_markup=ReplyKeyboardRemove())

    # Sia /find che /direct: il prossimo messaggio è il nome da cercare
    # (prima /direct salvava il tipo, es. "files", come termine di ricerca)
    return ELEMENTSEARCH


def elementsearch(update, context):
    context.user_data['elementseach'] = update.message.text

    if context.user_data['search_type'] == "/direct":
        return result(update, context)

    # /find: chiede quanti risultati mostrare DOPO aver ricevuto il nome
    update.message.reply_text("Quanti file vuoi visualizzare? (Solo numeri)", parse_mode=ParseMode.MARKDOWN,
                              reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
    return RESULT


def result(update, context):

    link = "https://www.androidfilehost.com/?w=search&s=" + context.user_data['elementseach'].lower().replace(" ", "-") + \
        "&type=" + context.user_data['type']

    if context.user_data['search_type'] == '/find':
        try:
            nfile = int(update.message.text) - 1
        except ValueError:
            nfile = 4
    else:
        nfile = 4

    try:
        r = requests.get(url_api, params={'search': context.user_data['elementseach'],
                                          'type': context.user_data['type']},
                         allow_redirects=True, timeout=20)
        json_data = json.loads(r.text)
        update.message.reply_text("Ho cercato: \n`" +
                                  link + "`", parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(
                                      [[InlineKeyboardButton(text="Scopri di più",
                                                             url=link)]]))

        # afhsearch-api restituisce una lista; le versioni vecchie un dict {"0": ..., "1": ...}
        if isinstance(json_data, dict):
            json_data = [json_data[k] for k in sorted(json_data, key=int)]
        if not json_data:
            raise ValueError("nessun risultato")

        for index, item in enumerate(json_data):
            if index <= nfile:
                if (context.user_data['type'] == 'files'):
                    textMessage = ("📦 [" + item['name'] + "](" +
                                   item['url'] + ")\n\n⬇️ `(" + item['ndownload'] + ")`" + "\nℹ️ *" + item['size'] + "\n🗓️ " + item['upload_date'] + "*")
                if (context.user_data['type'] == 'devices'):
                    textMessage = ("📲 [" + item['name'] + "](" +
                                   item['url'] + ")\n\n📱 `(" + item['codename'] + ")`")
                if (context.user_data['type'] == 'developers'):
                    textMessage = ("👤 [" + item['name'] + "](" +
                                   item['url'] + ")")
                update.message.reply_text(textMessage,
                                          parse_mode='Markdown', reply_markup=ReplyKeyboardRemove())

    except Exception as e:
        logger.warning("Ricerca fallita: %s", e)
        update.message.reply_text("*Nessun file trovato. Prova a cercare qualcosa di più specifico*",
                                  parse_mode='Markdown', reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END


def dona(update, context):
    update.message.reply_text("Codice sorgente: \n" +
                              "[AFHSearchBot](https://github.com/Fast0n/AFHSearchBot)\n\n" +
                              "Sviluppato da: \n" +
                              "[Fast0n](https://github.com/Fast0n)\n\n" +
                              "🍺 Se sei soddisfatto offrimi una birra 🍺", parse_mode=ParseMode.MARKDOWN, reply_markup=InlineKeyboardMarkup(
                                  [[InlineKeyboardButton(text="Dona",
                                                         url="https://paypal.me/Fast0n/")]]))
    return ConversationHandler.END


def error(update, context):
    """Log errors caused by updates"""
    logger.warning('Update "%s" caused error "%s"', update, context.error)


def main():
    """Starts the bot"""
    print("Avvio AFHSearchBot")

    # Create the Updater
    updater = Updater(token, use_context=True)

    # Get the dispatcher to register handlers
    dp = updater.dispatcher

    conv_handler = ConversationHandler(
        entry_points=[MessageHandler(Filters.text & (~Filters.regex(
            '^(/start)$') & (~Filters.regex('^(/dona)$')) & (~Filters.regex('^(/direct)$') & (~Filters.regex('^(/find)$')))), find)],

        states={

            NAME: [MessageHandler(Filters.text & (~Filters.regex('^(/start)$') & (~Filters.regex('^(/dona)$'))), name)],
            ELEMENTSEARCH: [MessageHandler(Filters.text & (~Filters.regex('^(/start)$') & (~Filters.regex('^(/dona)$'))), elementsearch)],
            RESULT: [MessageHandler(Filters.text & (~Filters.regex('^(/start)$') & (~Filters.regex('^(/dona)$'))), result)],

        },

        fallbacks=[MessageHandler(Filters.text & (
            Filters.regex('^(Stop)$')), start)]

    )

    # Register handlers
    dp.add_handler(conv_handler)
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("find", find))
    dp.add_handler(CommandHandler("direct", find))
    dp.add_handler(CommandHandler("dona", dona))

    # Register error handler
    dp.add_error_handler(error)

    # Start the Bot
    updater.start_polling()
    updater.idle()


if __name__ == '__main__':
    main()
