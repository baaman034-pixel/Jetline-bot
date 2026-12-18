import os, json
from datetime import datetime, timedelta
import telebot
from flask import Flask
from telebot import types

BOT_TOKEN = os.environ.get("BOT_TOKEN")
bot = telebot.TeleBot(BOT_TOKEN, threaded=False)
app = Flask(__name__)

COURIERS = ["Бекжан", "Мавлюдин", "Жакшылык", "Баяман"]
FILE = "orders.json"

def load():
    try:
        with open(FILE, encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save(data):
    with open(FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def make_report(orders, title):
    text = f"📊 {title}\n\n"
    total = 0
    for name in COURIERS:
        n = sum(1 for o in orders if o.get("courier")==name)
        text += f"{name}: {n} заказов\n"
        total += n
    text += f"\nИТОГО: {total} заказов"
    return text

@bot.message_handler(commands=['start'])
def start(m):
    bot.send_message(m.chat.id, "🚀 JETLINE EXPRESS - Админ\n\n1. Сфоткай бумажку и отправь сюда\n2. Выбери курьера\n3. Команда /report - отчет", reply_markup=types.ReplyKeyboardRemove())

@bot.message_handler(content_types=['photo'])
def photo(m):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("Бекжан", callback_data="courier_Бекжан"), types.InlineKeyboardButton("Мавлюдин", callback_data="courier_Мавлюдин"))
    kb.add(types.InlineKeyboardButton("Жакшылык", callback_data="courier_Жакшылык"), types.InlineKeyboardButton("Баяман", callback_data="courier_Баяман"))
    bot.send_message(m.chat.id, "📸 Фото получил!\n\nКто забрал заказ?", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("courier_"))
def choose(c):
    courier = c.data.replace("courier_", "")
    orders = load()
    orders.append({"courier": courier, "date": datetime.now().strftime("%Y-%m-%d %H:%M")})
    save(orders)
    bot.edit_message_text(f"✅ Заказ записан за: {courier}", c.message.chat.id, c.message.message_id)

@bot.message_handler(commands=['report'])
def report(m):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("📅 Сегодня", callback_data="report_today"), types.InlineKeyboardButton("📆 Неделя", callback_data="report_week"))
    kb.add(types.InlineKeyboardButton("📊 Все время", callback_data="report_all"))
    bot.send_message(m.chat.id, "Какой отчет показать?", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("report_"))
def report_cb(c):
    orders = load()
    today = datetime.now().strftime("%Y-%m-%d")
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    if c.data == "report_today":
        filt = [o for o in orders if o.get("date","").startswith(today)]
        title = "ОТЧЕТ ЗА СЕГОДНЯ"
    elif c.data == "report_week":
        filt = [o for o in orders if o.get("date","")[:10] >= week_ago]
        title = "ОТЧЕТ ЗА НЕДЕЛЮ"
    else:
        filt = orders
        title = "ОТЧЕТ ЗА ВСЕ ВРЕМЯ"
    bot.edit_message_text(make_report(filt, title), c.message.chat.id, c.message.message_id)

@app.route('/')
def index():
    return "Jetline bot is running!"

if __name__ == "__main__":
    import threading
    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))).start()
    bot.infinity_polling()
