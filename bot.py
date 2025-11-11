# bot.py — Full Admin + WebApp Integration + User Registration + Language + Order Actions
import os
import json
import telebot
import pandas as pd
import traceback 
from telebot import types
from dotenv import load_dotenv
from datetime import datetime

# ---------------------- LOAD SETTINGS ----------------------
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID") or 0)
API_HOST = os.getenv("API_HOST", "").rstrip("/")
EXCEL_FILE = "orders.xlsx"
USERS_FILE = "users.json"

bot = telebot.TeleBot(BOT_TOKEN)

# Mahsulot options kalitlarini tarjima qilish uchun lug'at
# WebApp dan keladigan kalitlarni (size, lock_type) tarjima qiladi
OPTION_LABELS = {
    'size': {'uz': 'O‘lcham', 'ru': 'Размер'},
    'lock_type': {'uz': 'Qulf turi', 'ru': 'Тип замка'},
    'color': {'uz': 'Rang', 'ru': 'Цвет'},
}

# WebApp dan keladigan option qiymatlarini tarjima qiladi
OPTION_VALUES = {
    'Zamokli': {'uz': 'Zamokli', 'ru': 'С замком'},
    'Zamoksiz': {'uz': 'Zamoksiz', 'ru': 'Без замка'},
    'Barcha ranglar mavjud': {'uz': 'Barcha ranglar mavjud', 'ru': 'Все цвета доступны'},
    # Boshqa opsional qiymatlarni ham qo'shing (masalan, "Yashil", "Qizil" kabi)
    # Agar qiymat faqat raqam bo'lsa, uni tarjima qilish shart emas.
}


# ---------------------- LANGUAGE DICTIONARY ----------------------
MESSAGES = {
    'start_uz': "👋 Salom, {name}!",
    'start_ru': "👋 Привет, {name}!",
    'settings_uz': "⚙️ Sozlamalar menyusi:",
    'settings_ru': "⚙️ Меню настроек:",
    'lang_change_prompt_uz': "Tilni tanlang:",
    'lang_change_prompt_ru': "Выберите язык:",
    'lang_success_uz': "✅ Til o‘zgartirildi.",
    'lang_success_ru': "✅ Язык изменен.",
    'no_permission_uz': "❌ Sizda ruxsat yo‘q.",
    'no_permission_ru': "❌ У вас нет разрешения.",
    'start_prompt_uz': "🤖 Ecoprom bot ishga tushdi...",
    'start_prompt_ru': "🤖 Бот Ecoprom запущен...",
    'contact_uz': "📞 +998901234567\n🌐 https://ecoprom.uz",
    'contact_ru': "📞 +998901234567\n🌐 https://ecoprom.uz",
    'back_to_main_uz': "🔙 Asosiy menyuga qaytdingiz.",
    'back_to_main_ru': "🔙 Вы вернулись в главное меню.",
    'not_understood_uz': "🤖 Men tushunmadim. /start bosing yoki menyudan tanlang.",
    'not_understood_ru': "🤖 Я не понял. Нажмите /start или выберите из меню.",
    'order_empty_uz': "Savatcha bo‘sh. Buyurtma bekor qilindi.",
    'order_empty_ru': "Корзина пуста. Заказ отменен.",
    'order_error_uz': "❌ Buyurtmani qayta ishlashda kutilmagan xatolik yuz berdi. Iltimos, keyinroq urinib ko'ring.",
    'order_error_ru': "❌ При обработке заказа произошла ошибка. Попробуйте позже.",
    'orders_none_uz': "📭 Buyurtmalar mavjud emas.",
    'orders_none_ru': "📭 Заказы отсутствуют.",
    'cancelled_uz': "❌ Bekor qilindi.",
    'cancelled_ru': "❌ Отменено.",
    
    # Tugmalar uchun kalitlar
    'products_btn_uz': "🛍 Mahsulotlar",
    'products_btn_ru': "🛍 Продукты",
    'contact_btn_uz': "📞 Aloqa",
    'contact_btn_ru': "📞 Контакт",
    'settings_btn_uz': "⚙️ Sozlamalar",
    'settings_btn_ru': "⚙️ Настройки",
    
    'add_product_btn_uz': "➕ Mahsulot qo‘shish",
    'add_product_btn_ru': "➕ Добавить продукт",
    'admin_products_btn_uz': "📋 Mahsulotlar (Admin)",
    'admin_products_btn_ru': "📋 Продукты (Админ)",
    'admin_orders_btn_uz': "📦 Buyurtmalar (Admin)",
    'admin_orders_btn_ru': "📦 Заказы (Админ)",
    
    'back_btn_text_uz': "⬅️ Orqaga",
    'back_btn_text_ru': "⬅️ Назад",
    'lang_change_btn_text_uz': "🌐 Tilni o‘zgartirish",
    'lang_change_btn_text_ru': "🌐 Изменить язык",
    'open_catalog_btn_uz': "🛒 Katalogni ochish",
    'open_catalog_btn_ru': "🛒 Открыть каталог",
    'open_catalog_prompt_uz': "📦 Katalogni ochish uchun tugmani bosing:",
    'open_catalog_prompt_ru': "📦 Нажмите кнопку, чтобы открыть каталог:",

    # Buyurtma Xabarlari Kalitlari
    'new_order_uz': "🧾 <b>Yangi buyurtma</b>",
    'new_order_ru': "🧾 <b>Новый заказ</b>",
    'rate_uz': "💵 Kurs",
    'rate_ru': "💵 Курс",
    'products_list_uz': "<b>Mahsulotlar:</b>",
    'products_list_ru': "<b>Продукты:</b>",
    'total_uz': "💰 <b>Jami:</b>",
    'total_ru': "💰 <b>Итого:</b>",
    'status_new_uz': "Status: <b>Yangi</b>",
    'status_new_ru': "Статус: <b>Новый</b>",
    'unit_uz': "dona",
    'unit_ru': "шт",
    'currency_uz': "so‘m",
    'currency_ru': "сум",
    
    # Foydalanuvchi Xabarlari Kalitlari
    'user_pending_uz': "🕒 <b> Buyurtma tasdiqlanishi kutilmoqda!</b>",
    'user_pending_ru': "🕒 <b> Ожидается подтверждение заказа!</b>",
    'user_details_uz': "<b>Buyurtma tafsilotlari:</b>",
    'user_details_ru': "<b>Детали заказа:</b>",
    'user_contact_prompt_uz': "\n\n Tez orada operatorimiz siz bilan bog‘lanadi.",
    'user_contact_prompt_ru': "\n\n Скоро наш оператор свяжется с вами.",
}

def get_text(chat_id, key):
    """Foydalanuvchi tiliga mos matnni qaytaradi."""
    users = load_users()
    lang = users.get(str(chat_id), {}).get('lang', 'uz')
    
    if chat_id in user_reg and 'lang' in user_reg[chat_id]:
        lang = user_reg[chat_id]['lang']

    full_key = f"{key}_{lang}"
    return MESSAGES.get(full_key, MESSAGES.get(f"{key}_uz", f"[{key}] Matn topilmadi."))


# ---------------------- HELPERS ----------------------

def format_options_for_telegram(item, lang_code):
    """Mahsulot opsiyalarini kerakli tilga tarjima qilib formatlaydi."""
    options_str = ""
    if item.get('options'):
        options_str_list = []
        for key, value in item['options'].items():
            
            # 1. Option nomini tarjima qilish
            # Agar OPTION_LABELS ichida bo'lsa, tilga mos nomni olamiz. Aks holda, kalitni qoldiramiz.
            label = OPTION_LABELS.get(key, {}).get(lang_code, key.capitalize())
            
            # 2. Option qiymatini tarjima qilish
            # Agar OPTION_VALUES ichida bo'lsa, tilga mos qiymatni olamiz. Aks holda, asl qiymatni qoldiramiz.
            translated_value = OPTION_VALUES.get(value, {}).get(lang_code, value)
            
            options_str_list.append(f"{label}: {translated_value}")

        options_str = f" ({'; '.join(options_str_list)})" 
    return options_str

def main_menu_markup(chat_id):
    """Foydalanuvchi tiliga mos asosiy menyu tugmalarini yaratadi."""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    
    products_btn = get_text(chat_id, 'products_btn')
    contact_btn = get_text(chat_id, 'contact_btn')
    settings_btn = get_text(chat_id, 'settings_btn')
    
    markup.add(products_btn, contact_btn, settings_btn) 
    
    if chat_id == ADMIN_CHAT_ID:
        add_product_btn = get_text(chat_id, 'add_product_btn')
        admin_products_btn = get_text(chat_id, 'admin_products_btn')
        admin_orders_btn = get_text(chat_id, 'admin_orders_btn')
        
        markup.add(add_product_btn, admin_products_btn, admin_orders_btn)
        
    return markup

def back_markup(chat_id): 
    m = types.ReplyKeyboardMarkup(resize_keyboard=True)
    m.add(get_text(chat_id, 'back_btn_text')) 
    return m

def save_order_to_excel(user_id, username, items, total):
    """Buyurtmani Excelga saqlaydi va indexni qaytaradi. Excelda doim O'zbekcha yoziladi."""
    
    def format_item_for_excel(item):
        name = item['name']
        qty = item['qty']
        price = item.get('price_uzs', 0)
        options = item.get('options')
        
        option_detail = ""
        if options:
            opts = []
            for key, value in options.items():
                # Excelga yozishda O'zbekcha label ishlatiladi (OPTION_LABELS ichida 'uz' kaliti)
                label = OPTION_LABELS.get(key, {}).get('uz', key.capitalize())
                # Qiymatni ham O'zbekchaga tarjima qilish (OPTION_VALUES ichida 'uz' kaliti)
                translated_value = OPTION_VALUES.get(value, {}).get('uz', value)
                
                opts.append(f"{label}: {translated_value}")
            option_detail = f" [{'; '.join(opts)}]" 
            
        return f"{name}{option_detail} ({qty} dona, {price:,} so‘m)"
    
    data = {
        "Sana": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "User ID": user_id,
        "Foydalanuvchi": username,
        "Mahsulotlar": ", ".join([format_item_for_excel(i) for i in items]),
        "Jami (so‘m)": total,
        "Status": "Yangi"
    }
    df_new = pd.DataFrame([data])
    
    if os.path.exists(EXCEL_FILE):
        df_old = pd.read_excel(EXCEL_FILE)
        if 'Status' not in df_old.columns:
            df_old['Status'] = 'Yangi'
            
        df = pd.concat([df_old, df_new], ignore_index=True)
        new_order_index = len(df) - 1 
    else:
        df = df_new
        new_order_index = 0

    df.to_excel(EXCEL_FILE, index=False)
    
    return new_order_index 

# ---------------------- USERS STORAGE ----------------------
def load_users():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
        except json.JSONDecodeError:
            return {}
    return {}

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

# ---------------------- USER REGISTRATION ----------------------
user_reg = {}

@bot.message_handler(commands=["start"])
def cmd_start(msg):
    chat_id = msg.chat.id
    users = load_users()

    if chat_id == ADMIN_CHAT_ID:
        bot.send_message(chat_id, get_text(chat_id, 'start').format(name='admin'), reply_markup=main_menu_markup(chat_id))
        return

    if str(chat_id) in users:
        user_name = users[str(chat_id)]['name']
        bot.send_message(chat_id, get_text(chat_id, 'start').format(name=user_name), reply_markup=main_menu_markup(chat_id))
        return

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add("🇺🇿 O'zbekcha", "🇷🇺 Русский")
    bot.send_message(chat_id, "Tilni tanlang | Выберите язык:", reply_markup=markup)
    user_reg[chat_id] = {"step": "lang"}


@bot.message_handler(func=lambda m: m.chat.id in user_reg and user_reg[m.chat.id].get("step") not in ["lang_change"])
def registration_steps(m):
    chat_id = m.chat.id
    step = user_reg[chat_id]["step"]
    
    if step == "lang":
        lang_code = 'uz'
        if m.text == "🇷🇺 Русский":
            lang_code = 'ru'
        user_reg[chat_id]["lang"] = lang_code
        user_reg[chat_id]["step"] = "name"
        
        prompt = "👋 Assalomu alaykum! Iltimos, ismingizni kiriting:" if lang_code == 'uz' else "👋 Здравствуйте! Пожалуйста, введите ваше имя:"
        bot.send_message(chat_id, prompt)
        return

    if step == "name":
        user_reg[chat_id]["name"] = m.text
        user_reg[chat_id]["step"] = "company"
        prompt = "🏢 Korxona nomini kiriting:" if user_reg[chat_id].get('lang') == 'uz' else "🏢 Введите название компании:"
        bot.send_message(chat_id, prompt)
    elif step == "company":
        user_reg[chat_id]["company"] = m.text
        user_reg[chat_id]["step"] = "phone"
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        btn_text = "📱 Telefon raqamni ulashish" if user_reg[chat_id].get('lang') == 'uz' else "📱 Поделиться номером телефона"
        markup.add(types.KeyboardButton(btn_text, request_contact=True))
        prompt = "📞 Telefon raqamingizni yuboring:" if user_reg[chat_id].get('lang') == 'uz' else "📞 Отправьте свой номер телефона:"
        bot.send_message(chat_id, prompt, reply_markup=markup)

@bot.message_handler(content_types=["contact"])
def handle_contact(m):
    chat_id = m.chat.id
    if chat_id in user_reg and user_reg[chat_id]["step"] == "phone":
        user_reg[chat_id]["phone"] = m.contact.phone_number
        save_user_info(chat_id)

def save_user_info(chat_id):
    users = load_users()
    reg = user_reg[chat_id]
    users[str(chat_id)] = {
        "name": reg["name"],
        "company": reg["company"],
        "phone": reg["phone"],
        "lang": reg.get("lang", "uz")
    }
    save_users(users)
    user_reg.pop(chat_id, None)
    
    msg_text = "✅ Ro‘yxatdan o‘tish yakunlandi!" if reg.get('lang') == 'uz' else "✅ Регистрация завершена!"
    bot.send_message(chat_id, msg_text, reply_markup=main_menu_markup(chat_id))

# ---------------------- SHOP (WEBAPP) ----------------------
@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'products_btn'))
def open_shop(m):
    chat_id = m.chat.id
    web_app_url = f"{API_HOST}/shop"
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    
    open_catalog_btn = get_text(chat_id, 'open_catalog_btn')
    back_btn = get_text(chat_id, 'back_btn_text')

    markup.add(types.KeyboardButton(open_catalog_btn, web_app=types.WebAppInfo(url=web_app_url)))
    markup.add(back_btn)
    
    bot.send_message(chat_id, get_text(chat_id, 'open_catalog_prompt'), reply_markup=markup)

# ---------------------- WEBAPP DATA (ORDER) ----------------------
@bot.message_handler(content_types=["web_app_data"])
def handle_web_app_data(msg):
    try:
        data = json.loads(msg.web_app_data.data)

        items = data.get("items", [])
        total_uzs = data.get("total_uzs", 0) 
        usd_rate = data.get("usd_rate", "N/A")

        if not items:
            bot.send_message(msg.chat.id, get_text(msg.chat.id, 'order_empty'))
            return

        users = load_users()
        user_info = users.get(str(msg.chat.id), {"name": msg.from_user.full_name, "company": "-", "phone": "-"})
        
        # Admin va Userning tillarini aniqlash
        admin_lang_code = users.get(str(ADMIN_CHAT_ID), {}).get('lang', 'uz')
        user_lang_code = users.get(str(msg.chat.id), {}).get('lang', 'uz')
        
        # --------------- 1. ADMIN XABARINI YARATISH (Adminning tilida) ---------------
        
        admin_text = (
            f"{get_text(ADMIN_CHAT_ID, 'new_order')}\n\n"
            f"👤 {user_info.get('name', '-')}\n"
            f"🏢 {user_info.get('company', '-')}\n"
            f"📞 {user_info.get('phone', '-')}\n"
            f"{get_text(ADMIN_CHAT_ID, 'rate')}: {usd_rate} UZS/USD\n\n"
            f"{get_text(ADMIN_CHAT_ID, 'products_list')}\n"
        )
        for i in items:
            price = i.get('price_uzs', 0) 
            # ✅ ADMIN tilida opsiyalarni formatlash
            options_str = format_options_for_telegram(i, admin_lang_code) 
            unit = get_text(ADMIN_CHAT_ID, 'unit')
            currency = get_text(ADMIN_CHAT_ID, 'currency')
            
            admin_text += f"📦 {i['name']}{options_str} — {i['qty']} {unit} × {price:,} {currency}\n"
        
        admin_text += f"\n{get_text(ADMIN_CHAT_ID, 'total')} {int(total_uzs):,} {get_text(ADMIN_CHAT_ID, 'currency')}\n"
        admin_text += f"{get_text(ADMIN_CHAT_ID, 'status_new')}"

        # --------------- 2. USER XABARINI YARATISH (Foydalanuvchi tilida) ---------------
        
        user_text = (
            f"{get_text(msg.chat.id, 'user_pending')}\n\n"
            f"{get_text(msg.chat.id, 'user_details')}\n"
            f"{get_text(msg.chat.id, 'rate')}: {usd_rate} UZS/USD\n\n"
            f"{get_text(msg.chat.id, 'products_list')}\n"
        )
        for i in items:
            price = i.get('price_uzs', 0) 
            # ✅ USER tilida opsiyalarni formatlash
            options_str = format_options_for_telegram(i, user_lang_code) 
            unit = get_text(msg.chat.id, 'unit')
            currency = get_text(msg.chat.id, 'currency')
            
            user_text += f"📦 {i['name']}{options_str} — {i['qty']} {unit} × {price:,} {currency}\n"
        
        user_text += f"\n{get_text(msg.chat.id, 'total')} {int(total_uzs):,} {get_text(msg.chat.id, 'currency')}"
        user_text += get_text(msg.chat.id, 'user_contact_prompt')


        # --------------- 3. MA'LUMOTLARNI SAQLASH VA YUBORISH ---------------
        
        order_index = save_order_to_excel(msg.chat.id, user_info.get("name", msg.from_user.full_name), items, total_uzs) 
        
        # Userga yuborish
        bot.send_message(msg.chat.id, user_text, parse_mode="HTML", reply_markup=main_menu_markup(msg.chat.id))

        # Administratorga yuborish
        if ADMIN_CHAT_ID:
            admin_markup = types.InlineKeyboardMarkup()
            # Tugma matnlari Admin tiliga moslanishi
            btn_accept = "✅ Qabul qilish" if admin_lang_code == 'uz' else "✅ Принять" 
            btn_reject = "❌ Rad etish" if admin_lang_code == 'uz' else "❌ Отклонить"
            
            admin_markup.add(
                types.InlineKeyboardButton(btn_accept, callback_data=f"order_accept_{order_index}_{msg.chat.id}"),
                types.InlineKeyboardButton(btn_reject, callback_data=f"order_reject_{order_index}_{msg.chat.id}")
            )
            bot.send_message(ADMIN_CHAT_ID, admin_text, parse_mode="HTML", reply_markup=admin_markup)

    except Exception as e:
        error_details = traceback.format_exc()
        bot.send_message(msg.chat.id, get_text(msg.chat.id, 'order_error'), reply_markup=main_menu_markup(msg.chat.id))
        if ADMIN_CHAT_ID:
            data_log = msg.web_app_data.data[:500] if hasattr(msg.web_app_data, 'data') else 'N/A'
            bot.send_message(ADMIN_CHAT_ID, f"❌ Veb App Buyurtmasida Kutilmagan Xato:\n\n**Data:** {data_log}\n\n**Traceback:**\n{error_details}")


# ---------------------- SETTINGS / LANGUAGE CHANGE ----------------------

@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'settings_btn'))
def settings_menu(m):
    chat_id = m.chat.id
    text = get_text(chat_id, 'settings')
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(get_text(chat_id, 'lang_change_btn_text'))
    markup.add(get_text(chat_id, 'back_btn_text'))
    
    bot.send_message(chat_id, text, reply_markup=markup)


@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'lang_change_btn_text'))
def language_change_start(m):
    chat_id = m.chat.id
    text = get_text(chat_id, 'lang_change_prompt')
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add("🇺🇿 O'zbekcha", "🇷🇺 Русский")
    markup.add(get_text(chat_id, 'back_btn_text')) 
    
    user_reg[chat_id] = {"step": "lang_change"} 
    
    bot.send_message(chat_id, text, reply_markup=markup)


@bot.message_handler(func=lambda m: m.chat.id in user_reg and user_reg[m.chat.id].get("step") == "lang_change")
def language_change_process(m):
    chat_id = m.chat.id
    
    if m.text == get_text(chat_id, 'back_btn_text'):
        user_reg.pop(chat_id, None)
        settings_menu(m)
        return

    lang_code = 'uz'
    if m.text == "🇷🇺 Русский":
        lang_code = 'ru'
        
    users = load_users()
    if str(chat_id) in users:
        users[str(chat_id)]['lang'] = lang_code
        save_users(users)
        
        msg_text = get_text(chat_id, 'lang_success')
        bot.send_message(chat_id, msg_text, reply_markup=main_menu_markup(chat_id))
        user_reg.pop(chat_id, None)
    else:
        bot.send_message(chat_id, "Iltimos, avval /start buyrug'ini bosing.", reply_markup=main_menu_markup(chat_id))
        user_reg.pop(chat_id, None)

# ---------------------- INLINE CALLBACK HANDLER ----------------------
@bot.callback_query_handler(func=lambda call: call.data.startswith('order_'))
def callback_admin_actions(call):
    chat_id = call.message.chat.id
    if chat_id != ADMIN_CHAT_ID:
        bot.answer_callback_query(call.id, "❌ Ruxsat yo‘q.")
        return

    try:
        parts = call.data.split('_')
        if len(parts) < 4:
            bot.answer_callback_query(call.id, "Ma'lumot formati noto'g'ri.")
            return
            
        action, index_str, user_chat_id_str = parts[1], parts[2], parts[3]
        order_index = int(index_str)
        user_chat_id = int(user_chat_id_str)
        
        df = pd.read_excel(EXCEL_FILE)
        if 'Status' not in df.columns:
            df['Status'] = 'Yangi'
        
        users = load_users()
        user_lang = users.get(str(user_chat_id), {}).get('lang', 'uz')
        
        # ✅ Foydalanuvchi xabarlari dinamik tilga o'tkazildi
        if action == 'accept':
            new_status = 'Qabul qilindi'
            admin_answer = "✅ Buyurtma qabul qilindi."
            user_message = "✅ **Buyurtmangiz operator tomonidan qabul qilindi!** Tez orada siz bilan bog'lanishadi." if user_lang == 'uz' else "✅ **Ваш заказ принят оператором!** Скоро с вами свяжутся."
            status_text = "<b>✅ Qabul qilindi</b>"
            
        elif action == 'reject':
            new_status = 'Rad etildi'
            admin_answer = "❌ Buyurtma rad etildi."
            user_message = "❌ **Buyurtmangiz operator tomonidan rad etildi!** Iltimos, boshqa mahsulot tanlang yoki aloqaga chiqing." if user_lang == 'uz' else "❌ **Ваш заказ отклонен оператором!** Пожалуйста, выберите другой товар или свяжитесь с нами."
            status_text = "<b>❌ Rad etildi</b>"
        
        elif action == 'done':
            new_status = 'Bajarildi'
            admin_answer = "✅ Buyurtma bajarilgan deb belgilandi."
            user_message = "✅ **Sizning buyurtmangiz tayyorlandi va bajarildi!**" if user_lang == 'uz' else "✅ **Ваш заказ подготовлен и выполнен!**"
            status_text = "<b>✅ Bajarildi</b>"
        
        else:
            bot.answer_callback_query(call.id, "Noma'lum amal.")
            return

        df.loc[order_index, 'Status'] = new_status
        df.to_excel(EXCEL_FILE, index=False)
        
        if action != 'done':
            new_admin_text = call.message.html_text.replace("Status: <b>Yangi</b>", f"Status: {status_text}").replace("Status: <b>Qabul qilindi</b>", f"Status: {status_text}")
            
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=call.message.message_id,
                text=new_admin_text,
                parse_mode="HTML",
                reply_markup=None
            )
        else:
            bot.edit_message_reply_markup(
                chat_id=chat_id,
                message_id=call.message.message_id,
                reply_markup=None
            )
        
        if user_chat_id:
             bot.send_message(user_chat_id, user_message, parse_mode="HTML")

        bot.answer_callback_query(call.id, admin_answer)

    except Exception as e:
        error_details = traceback.format_exc()
        bot.answer_callback_query(call.id, f"❌ Xatolik: {e}")
        bot.send_message(ADMIN_CHAT_ID, f"Callback xatosi: {error_details}")


# ---------------------- ADMIN BUYURTMALAR RO'YXATI ----------------------
@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'admin_orders_btn'))
def admin_orders(m):
    if m.chat.id != ADMIN_CHAT_ID:
        bot.send_message(m.chat.id, get_text(m.chat.id, 'no_permission'), reply_markup=main_menu_markup(m.chat.id))
        return

    if not os.path.exists(EXCEL_FILE):
        bot.send_message(m.chat.id, get_text(m.chat.id, 'orders_none'), reply_markup=main_menu_markup(m.chat.id))
        return

    try:
        df = pd.read_excel(EXCEL_FILE)
        
        if 'Status' not in df.columns:
            df['Status'] = 'Yangi'
        
        for index, row in df.iloc[::-1].head(10).iterrows(): 
            status = row['Status']
            status_emoji = "🆕" if status == 'Yangi' else "✅" if status == 'Bajarildi' else "➡️" if status == 'Qabul qilindi' else "❌"
            
            user_id = row.get('User ID')
            if pd.isna(user_id):
                user_id = 0 
            else:
                user_id = int(user_id)
            
            text = (
                f"{status_emoji} <b>Buyurtma #{index + 1}</b>\n" 
                f"📅 {row['Sana']}\n"
                f"👤 {row['Foydalanuvchi']}\n"
                f"📦 {row['Mahsulotlar']}\n"
                f"💰 {row['Jami (so‘m)']:,} so‘m\n"
                f"Status: <b>{status}</b>"
            )

            markup = types.InlineKeyboardMarkup()
            
            users = load_users()
            user_info = users.get(str(user_id), {})
            phone = user_info.get('phone', 'N/A')
            
            if phone != 'N/A':
                markup.add(
                    types.InlineKeyboardButton(f"📞 {phone}", url=f"tel:{phone}")
                )
            
            if status == 'Yangi' or status == 'Qabul qilindi':
                markup.add(
                    types.InlineKeyboardButton("✅ Bajarildi", callback_data=f"order_done_{index}_{user_id}")
                )
            
            bot.send_message(m.chat.id, text, parse_mode="HTML", reply_markup=markup)
            
    except Exception as e:
        error_details = traceback.format_exc()
        bot.send_message(m.chat.id, f"❌ Xatolik: {e}\n\n{error_details}")


# ---------------------- MAHSULOT QO‘SHISH (ADMIN) ----------------------
adding_product = {}

@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'add_product_btn'))
def add_product_start(m):
    if m.chat.id != ADMIN_CHAT_ID:
        bot.send_message(m.chat.id, "❌ Ruxsat yo‘q.")
        return
    bot.send_message(m.chat.id, "🧾 Mahsulot nomini kiriting:", reply_markup=back_markup(m.chat.id))
    adding_product[m.chat.id] = {"step": "name"}

@bot.message_handler(func=lambda m: m.chat.id in adding_product)
def add_product_process(m):
    step = adding_product[m.chat.id]["step"]
    chat_id = m.chat.id 
    
    if m.text == get_text(chat_id, 'back_btn_text'):
        adding_product.pop(chat_id, None)
        bot.send_message(chat_id, get_text(chat_id, 'cancelled'), reply_markup=main_menu_markup(chat_id))
        return

    if step == "name":
        adding_product[chat_id]["name"] = m.text
        adding_product[chat_id]["step"] = "price"
        bot.send_message(chat_id, "💰 Narxini kiriting (so‘mda):")
    elif step == "price":
        if not m.text.isdigit():
            bot.send_message(chat_id, "❗ Faqat raqam kiriting.")
            return
        adding_product[chat_id]["price"] = int(m.text)
        adding_product[chat_id]["step"] = "img"
        bot.send_message(chat_id, "🖼 Rasm URL manzilini yuboring:")
    elif step == "img":
        name = adding_product[chat_id]["name"]
        price = adding_product[chat_id]["price"]
        img = m.text

        products_file = "products.json"

        if os.path.exists(products_file):
            with open(products_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = []

        product = {"name": name, "price": price, "images": [img]}
        data.append(product)
        with open(products_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        bot.send_message(chat_id, f"✅ Mahsulot qo‘shildi:\n\n📦 {name}\n💰 {price:,} so‘m", reply_markup=main_menu_markup(chat_id))
        adding_product.pop(chat_id, None)

# ---------------------- CONTACT / BACK ----------------------
@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'contact_btn') or m.text == get_text(m.chat.id, 'back_btn_text'))
def menu_handlers(m):
    chat_id = m.chat.id
    
    if m.text == get_text(chat_id, 'contact_btn'):
        text = get_text(chat_id, 'contact')
    elif m.text == get_text(chat_id, 'back_btn_text'):
        text = get_text(chat_id, 'back_to_main')
    
    bot.send_message(chat_id, text, reply_markup=main_menu_markup(chat_id))

# ---------------------- FALLBACK ----------------------
@bot.message_handler(func=lambda m: True)
def fallback(m):
    bot.send_message(m.chat.id, get_text(m.chat.id, 'not_understood'), reply_markup=main_menu_markup(m.chat.id))

# ---------------------- RUN ----------------------
if __name__ == "__main__":
    print(MESSAGES['start_prompt_uz'])
    bot.infinity_polling()