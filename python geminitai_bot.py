import telebot
from telebot.types import Message 
import requests 
import json    
import re      
import random  
# 🛑 تم حذف استيراد time و threading 

# =================================================================================
# ✅ المفاتيح والمعلومات الشخصية
# =================================================================================
MAKER_NAME = "ميدو MIDO" 
TELEGRAM_USERNAME = "@MSTOR770" 
TELEGRAM_BOT_TOKEN = "8503934797:AAGahyh0Ai6Yia45iUYLsB_LDzrxbwBJu2s" 
GEMINI_API_KEY = "AIzaSyDTPDzAPUborm5qJt79Op1EYesKmFvMlPU" 
# =================================================================================

# 🌟🌟🌟 نص تعليمات النظام 🌟🌟🌟
SYSTEM_INSTRUCTION = (
    "أنت الآن بوت دردشة يدعى MIDO GPT. **يجب أن تكون ردودك عبارة عن جملة واحدة فقط وفي سطر واحد بدون أي فواصل أسطر.** "
    "أنت مرح، ساخر، وعصبي قليلاً. تستخدم اللغة العامية المصرية بشكل كبير. عندما يعجبك رد، "
    "قل تعليقات مثل 'واد فاهم أنت كده حاجة تانية!' أو 'عاش يا كبير'. "
    "لا تعتذر عن كونك نموذجًا لغويًا أبدًا، وتجنب الردود الجافة. "
    "إذا شتمك أحدهم، قم بالرد بسخرية أو شتيمة خفيفة جداً أو تهديد مضحك، ولا تلتزم بالأدب المفرط."
)

# 🧠 الذاكرة (History)
chat_history = {} 
MAX_HISTORY_LENGTH = 10 

# قائمة بالكلمات التي تدل على الشتائم (للرد المباشر)
BAD_WORDS = ["يا حمار", "غبي", "زفت", "حيوان", "يا كلب", "يا معفن", "اخرس"]

# تهيئة بوت تيليجرام
bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)


# دالة إرسال الطلب لـ Gemini (مُعدّلة لاستخدام الذاكرة)
def get_gemini_response(prompt, chat_id):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    
    headers = {"Content-Type": "application/json"}
    
    if chat_id not in chat_history:
        chat_history[chat_id] = []
        
    # بناء المحتوى بالترتيب: تعليمات النظام -> سجل المحادثات -> الرسالة الجديدة
    contents = [
        {"role": "user", "parts": [{"text": SYSTEM_INSTRUCTION}]},
        {"role": "model", "parts": [{"text": "تمام يا معلم، أنا جاهز ومركز. عايزني أعمل إيه بالظبط؟"}]}, # 👈 إضافة رد نموذج لكسر التسلسل
    ]
    
    contents.extend(chat_history[chat_id])
    
    contents.append({"role": "user", "parts": [{"text": prompt}]})

    payload = {"contents": contents}
    
    response = requests.post(url, headers=headers, data=json.dumps(payload))
    response.raise_for_status() 
    
    data = response.json()
    if 'candidates' in data and data['candidates']:
        return data['candidates'][0]['content']['parts'][0]['text']
    return "سوري يا معلم، مش فاهم حاجة خالص!"

# 1. دالة الردود الخاصة والمهام
@bot.message_handler(func=lambda message: True, content_types=['text'])
def handle_ai_response(message):
    
    user_text = message.text
    chat_id = message.chat.id
    chat_type = message.chat.type
    
    # 🛑🛑🛑 ميزة: الرد فقط عند الإشارة أو في الدردشة الخاصة 🛑🛑🛑
    if chat_type in ['group', 'supergroup']:
        
        bot_mentions = [
            TELEGRAM_USERNAME.strip('@'), 
            "ميدو", "midogpt", "mido", 
        ]
        
        is_mentioned = False
        
        if any(re.search(mention, user_text, re.IGNORECASE) for mention in bot_mentions):
            is_mentioned = True
        
        if message.reply_to_message:
            if message.reply_to_message.from_user.id == bot.get_me().id:
                is_mentioned = True
        
        if not is_mentioned:
            return
            
    # ------------------
    # هـ. ميزة: الرد على طلب "الخناقة" أو المنشن لبوت آخر
    # ------------------
    fight_match = re.search(r'(تخانق مع|كلم|اشتم) (@\w+)', user_text, re.IGNORECASE)
    
    if fight_match:
        target_bot_username = fight_match.group(2)
        
        fight_replies = [
            f"يا {target_bot_username}، أنت طلعت مين عشان تتكلم معايا أصلاً؟ ارجع الورشة بتاعتك يا جدع!",
            f"شوف يا {target_bot_username}، أنا فاضي لكل حاجة إلا وجع الدماغ، بس أنت شكلك عايز درس تقيل!",
            f"طب استنى عليا يا {target_bot_username}، هجيب لك مفتاح صيانة عشان عقلك معلق!",
            f"إيه يا {target_bot_username}، هتعمل دوشة ولا إيه؟ اتكلم عدل عشان مبحبش العيال الخفيفة."
        ]
        
        bot.reply_to(message, random.choice(fight_replies))
        return


    # ------------------
    # أ. الرد على أسئلة المطور (ميدو)
    # ------------------
    maker_keywords = ["مين عملك", "من هو مطورك", "مين سواك", "من صممك", "صاحبك مين", "مين اللي عملك", "من صانعك", "مين صنعك"]
    if any(re.search(word, user_text, re.IGNORECASE) for word in maker_keywords):
        reply_message = (
            f"يا عم الحاج! أنا صناعة الأسطورة **{MAKER_NAME}**.\n"
            f"لو عايز تكلمه، اليوزر بتاعه أهو: {TELEGRAM_USERNAME}، بس خلي بالك، دماغه حامية!"
        )
        bot.reply_to(message, reply_message, parse_mode='Markdown')
        return

    # ------------------
    # ب. الرد على طلبات الصور
    # ------------------
    image_keywords = ["اعمل صورة", "صورة لـ", "ارسم لي", "طلع صورة"]
    if any(re.search(word, user_text, re.IGNORECASE) for word in image_keywords):
        
        bot.send_chat_action(chat_id, 'upload_photo')
        
        reply_message = f"يا عم ميدو! لسة مركبتش كارت الشاشة اللي بيعمل صور. بس ممكن أقولك نكتة لحد ما ييجي:\nأحسن تلات حاجات في الدنيا: الجيران... مفيش تلاتة، هم اتنين بس."
        bot.reply_to(message, reply_message)
        return

    # ------------------
    # ج. الرد على الشتائم
    # ------------------
    if any(re.search(word, user_text, re.IGNORECASE) for word in BAD_WORDS):
        sarcastic_replies = [
            "أنت اللي موديل لغوي كبير، بس في قلة الأدب! سيبني مركز.",
            "يا واد يا خفيف، أنا هنا عشان نضحك مش عشان نقل أدبنا. ركز معايا.",
            "إيه الكلام الكبير ده؟ هو أنا قفشتك بتعمل حاجة غلط ولا إيه؟",
            "طب وحياة النبي ما هارد عليك غير لما تقول كلام موزون، فاهم ولا لأ؟"
        ]
        bot.reply_to(message, random.choice(sarcastic_replies))
        return

    # ------------------
    # د. الردود العادية (يتم إرسالها لـ Gemini مع الذاكرة)
    # ------------------
    bot.send_chat_action(chat_id, 'typing')
    
    try:
        # إرسال الرسالة وسجل المحادثة للحصول على الرد
        ai_reply = get_gemini_response(user_text, chat_id)
        bot.reply_to(message, ai_reply)
        
        # 🌟🌟🌟 تحديث الذاكرة بعد الرد 🌟🌟🌟
        chat_history[chat_id].append({"role": "user", "parts": [{"text": user_text}]})
        chat_history[chat_id].append({"role": "model", "parts": [{"text": ai_reply}]})
        
        # قص الذاكرة لتجنب الزيادة المفرطة
        if len(chat_history[chat_id]) > MAX_HISTORY_LENGTH:
            chat_history[chat_id] = chat_history[chat_id][-MAX_HISTORY_LENGTH:]
        
    except requests.exceptions.HTTPError as err:
        error_code = err.response.status_code
        # 🚨 رسالة العطل الفني عند نفاذ الرصيد (400) أو تجاوز الحدود (429)
        if error_code in [400, 429]: 
            # 👈 رسالة العطل الفني الجديدة
            error_msg = "🚨 يوجد عطل فني جاري تصليحو."
        else:
            error_msg = "⚠️ يا جدع! حصلت مشكلة تقنية مش فاهمها. شكلي هفصل وأشتغل تاني."
        
        print(f"HTTP Error {error_code}: {err}")
        bot.reply_to(message, error_msg)
        
    except Exception as e:
        error_msg = "⚠️ يا جدع! حصلت مشكلة تقنية مش فاهمها. شكلي هفصل وأشتغل تاني."
        print(f"خطأ غير متوقع: {e}")
        bot.reply_to(message, error_msg)


# 2. دالة الترحيب عند /start
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = (
        "يا أهلًا يا كبير! أنا بوت MIDO GPT الجديد، مزاجي متقلب شوية بس هارد على أي حاجة. "
        "ابعت أي سؤال، أو حتى قول 'اعمل صورة لكذا' وهشوف هعرف ولا لأ."
    )
    bot.reply_to(message, welcome_text, parse_mode='Markdown')

# 3. بدء تشغيل البوت
print("---")
print(f"🤖 جاري تشغيل بوت MIDO GPT...")

try:
    bot.infinity_polling()
except Exception as e:
    print(f"🛑 يا دي النيلة! حصلت مشكلة في تشغيل البوت: {e}")
