import telebot
from telebot import types
import requests
from bs4 import BeautifulSoup

# --- إعداداتك ---
API_TOKEN = '8711760511:AAF1WBA3qQFTZUyTWQ3GKhAUC7O8cTaFfwI'
OWNER_ID = 8628634539 
ADMIN_ID = 1849932797 

bot = telebot.TeleBot(API_TOKEN)
users_data = {} 
admins_permissions = {ADMIN_ID: ['broadcast', 'view_users']} 

# --- دالة جلب الأرقام المحسنة ---
def fetch_numbers_improved():
    url = "https://getfreesmsnumber.com/"
    try:
        # إضافة headers لمحاكاة متصفح حقيقي وتجنب الحظر
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        found_numbers = []
        # البحث عن الأرقام في كل مكان ممكن (عناوين، روابط، أو فقرات)
        for tag in soup.find_all(['h4', 'a', 'div', 'p']):
            text = tag.text.strip()
            # شرط: يبدأ بعلامة +، يحتوي على أرقام فقط بعدها، وطوله مناسب
            if text.startswith('+') and any(char.isdigit() for char in text):
                clean_num = "".join(text.split()) # مسح المسافات
                if clean_num not in found_numbers and len(clean_num) > 8:
                    found_numbers.append(clean_num)
        
        return found_numbers[:6] # نأخذ أول 6 أرقام
    except Exception as e:
        print(f"Error fetching data: {e}")
        return []

# --- البوت الرئيسي ---
@bot.message_handler(commands=['start'])
def start(message):
    uid = message.from_user.id
    users_data[uid] = message.from_user.first_name
    
    # مسح الأزرار الكبيرة القديمة
    remove_kb = types.ReplyKeyboardRemove()
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_wa = types.InlineKeyboardButton("🟢 WhatsApp", callback_data='get_wa')
    btn_tg = types.InlineKeyboardButton("🔵 Telegram", callback_data='get_tg')
    btn_ig = types.InlineKeyboardButton("🟣 Instagram", callback_data='get_ig')
    markup.add(btn_wa, btn_tg, btn_ig)
    
    if uid == OWNER_ID or uid in admins_permissions:
        markup.add(types.InlineKeyboardButton("⚙️ لوحة التحكم", callback_data='admin_panel'))

    welcome_text = (
        "✔️ **Tiger OTP Bot** 🏳\n\n"
        "🎬 **Welcome To The Best OTP Bot!** 🔥\n\n"
        "🛍 **اختر الخدمة المطلوبة للحصول على رقم:**"
    )
    
    bot.send_message(message.chat.id, "جاري تحديث واجهة البوت...", reply_markup=remove_kb)
    bot.send_message(message.chat.id, welcome_text, reply_markup=markup, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda call: True)
def handle_query(call):
    uid = call.from_user.id
    
    if call.data.startswith('get_'):
        service = call.data.split('_')[1].upper()
        bot.answer_callback_query(call.id, f"جاري سحب أرقام لـ {service}...")
        
        # محاولة الجلب
        nums = fetch_numbers_improved()
        
        if nums:
            res = f"✅ **أرقام {service} المتاحة حالياً:**\n\n"
            for n in nums:
                res += f"📱 الرقم: `{n}`\n🔗 [اضغط هنا لاستلام كود OTP](https://getfreesmsnumber.com/)\n---\n"
            bot.send_message(call.message.chat.id, res, parse_mode='Markdown', disable_web_page_preview=True)
        else:
            bot.send_message(call.message.chat.id, "❌ الموقع لا يعرض أرقاماً حالياً. يرجى المحاولة بعد قليل أو التأكد من اتصالك.")

    elif call.data == 'admin_panel':
        # لوحة الإدارة (كما تم برمجتها سابقاً)
        admin_markup = types.InlineKeyboardMarkup(row_width=1)
        if uid == OWNER_ID or 'view_users' in admins_permissions.get(uid, []):
            admin_markup.add(types.InlineKeyboardButton("👥 عرض المستخدمين", callback_data='show_users'))
        admin_markup.add(types.InlineKeyboardButton("🔙 رجوع", callback_data='back_home'))
        bot.edit_message_text("🛠 لوحة الإدارة:", call.message.chat.id, call.message.message_id, reply_markup=admin_markup)

    elif call.data == 'show_users':
        users_list = "👥 قائمة المستخدمين:\n" + "\n".join([f"👤 {n} (`{i}`)" for i, n in users_data.items()])
        bot.send_message(call.message.chat.id, users_list, parse_mode='Markdown')

    elif call.data == 'back_home':
        bot.delete_message(call.message.chat.id, call.message.message_id)
        start(call.message)

if __name__ == "__main__":
    print("البوت يعمل الآن ومربوط بالموقع المجاني...")
    bot.polling(none_stop=True)
