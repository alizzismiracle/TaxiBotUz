import telebot
from telebot import types

TOKEN = "8433726035:AAGkweKdj4FFW506ePB5WH28cJL-OnJtIhw"
bot = telebot.TeleBot(TOKEN)

GROUP_ID = -1002952965952
user_data = {}

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("🚖 Taksi chaqirish"))
    bot.send_message(message.chat.id, "Salom! Taksi chaqirish uchun tugmani bosing 🚖", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "🚖 Taksi chaqirish")
def taxi_start(message):
    user_data[message.chat.id] = {}
    msg = bot.send_message(message.chat.id, "Viloyatingizni kiriting:")
    bot.register_next_step_handler(msg, ask_tuman)

def ask_tuman(message):
    user_data[message.chat.id]["viloyat"] = message.text
    msg = bot.send_message(message.chat.id, "Tumaningizni kiriting:")
    bot.register_next_step_handler(msg, ask_from)

def ask_from(message):
    user_data[message.chat.id]["tuman"] = message.text
    msg = bot.send_message(message.chat.id, "📍 Sizni qayerdan olish kerak?")
    bot.register_next_step_handler(msg, ask_to)

def ask_to(message):
    user_data[message.chat.id]["from"] = message.text
    msg = bot.send_message(message.chat.id, "📍 Qayerga olib borish kerak?")
    bot.register_next_step_handler(msg, ask_location)

def ask_location(message):
    user_data[message.chat.id]["to"] = message.text
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row(
        types.KeyboardButton("📍 Geolokatsiyani yuborish", request_location=True),
        types.KeyboardButton("⏭️ O‘tkazib yuborish")
    )
    msg = bot.send_message(
        message.chat.id,
        "📍 Geolokatsiyangizni yuboring\n\n(Bu haydovchi sizni osonroq topishi uchun yordam beradi)",
        reply_markup=markup
    )
    bot.register_next_step_handler(msg, ask_phone)

def ask_phone(message):
    if message.content_type == 'location':
        user_data[message.chat.id]["location"] = f"{message.location.latitude},{message.location.longitude}"
    else:
        user_data[message.chat.id]["location"] = "kiritilmagan"

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add(types.KeyboardButton("📞 Raqamni yuborish", request_contact=True))
    msg = bot.send_message(message.chat.id, "📞 Telefon raqamingizni yuboring:", reply_markup=markup)
    bot.register_next_step_handler(msg, confirm_order)

def confirm_order(message):
    if not message.contact:
        msg = bot.send_message(message.chat.id, "❗ Iltimos, raqamingizni yuboring 📞")
        bot.register_next_step_handler(msg, confirm_order)
        return

    user_data[message.chat.id]["phone"] = message.contact.phone_number
    data = user_data[message.chat.id]

    text = f"🚖 Yangi buyurtma!\n📍 Viloyat: {data['viloyat']}\n📍 Tuman: {data['tuman']}\n📍 Qayerdan: {data['from']}\n📍 Qayerga: {data['to']}"
    if data['location'] != "kiritilmagan":
        text += f"\n📍 Geolokatsiya: https://maps.google.com/?q={data['location']}"

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("✅ Buyurtmani qabul qilish", callback_data=f"accept_{message.chat.id}"))
    bot.send_message(GROUP_ID, text, reply_markup=markup)

    bot.send_message(message.chat.id, "✅ Buyurtmangiz yuborildi! Haydovchilar uni ko‘rib chiqishmoqda.")

@bot.callback_query_handler(func=lambda call: call.data.startswith("accept_"))
def accept_order(call):
    user_id = int(call.data.split("_")[1])
    driver_id = call.from_user.id
    if user_id in user_data:
        phone = user_data[user_id]["phone"]
        data = user_data[user_id]
        bot.send_message(driver_id,
            f"📞 Mijoz raqami: {phone}\n📍 Viloyat: {data['viloyat']}\n📍 Tuman: {data['tuman']}\n📍 Qayerdan: {data['from']}\n📍 Qayerga: {data['to']}")
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.send_message(user_id, "🚖 Buyurtmangiz haydovchi tomonidan qabul qilindi!")
        del user_data[user_id]

bot.polling(none_stop=True)
