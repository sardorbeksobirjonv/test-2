from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler,
    CallbackQueryHandler, MessageHandler,
    ContextTypes, filters
)
import time

TOKEN = "8543981102:AAFwlorQQpa2TVqq6tIQUyXaJ0qDRcQW48U"
ADMIN = 7032024055

teachers = {}
students = {}

# ================= MENU =================

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🧠 Test ishlash", callback_data="start_test")],
        [InlineKeyboardButton("👤 Shaxsiy kabinet", callback_data="cabinet")]
    ])

# ================= START =================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id

    if chat_id == ADMIN:
        await update.message.reply_text(
            "👨‍💻 ADMIN PANEL",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("➕ Teacher qo‘shish", callback_data="add_teacher")],
                [InlineKeyboardButton("❌ Teacher o‘chirish", callback_data="del_teacher")],
                [InlineKeyboardButton("📢 Reklama yuborish", callback_data="broadcast")]
            ])
        )
        return

    if chat_id in teachers:
        await update.message.reply_text(
            f"👨‍🏫 Teacher: {teachers[chat_id]['name']}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📁 Bo‘lim qo‘shish", callback_data="new_section")],
                [InlineKeyboardButton("🧠 Javob kiritish", callback_data="set_answer")]
            ])
        )
        return

    if chat_id not in students:
        await update.message.reply_text("👋 Ism familiyangizni kiriting:")
        context.user_data["step"] = "reg_name"
    else:
        await update.message.reply_text("👋 Xush kelibsiz!", reply_markup=main_menu())

# ================= TEXT HANDLER =================

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    step = context.user_data.get("step")
    text = update.message.text
    chat_id = update.message.chat_id

    if step == "reg_name":
        students[chat_id] = {"name": text, "history": [], "blocked_sections": set()}
        await update.message.reply_text("🎉 Ro‘yxatdan o‘tdingiz!", reply_markup=main_menu())
        context.user_data["step"] = None

    elif step == "add_teacher":
        try:
            tid, name = text.split("|")
            teachers[int(tid)] = {"name": name, "sections": {}}
            await update.message.reply_text("✅ Teacher qo‘shildi!")
        except:
            await update.message.reply_text("❌ Format: id|Ism")
        context.user_data["step"] = None

    elif step == "del_teacher":
        try:
            tid = int(text)
            teachers.pop(tid)
            await update.message.reply_text("❌ Teacher o‘chirildi!")
        except:
            await update.message.reply_text("❌ Noto‘g‘ri ID")
        context.user_data["step"] = None

    elif step == "broadcast":
        for uid in students:
            try:
                await context.bot.send_message(uid, text)
            except:
                pass
        await update.message.reply_text("📢 Yuborildi!")
        context.user_data["step"] = None

    elif step == "add_section":
        if chat_id in teachers:
            teachers[chat_id]["sections"][text] = {"answers": {}}
            await update.message.reply_text("✅ Bo‘lim yaratildi!")
        else:
            await update.message.reply_text("❌ Siz teacher emassiz!")
        context.user_data["step"] = None

    elif step == "set_answers":
        s = context.user_data.get("section")
        if chat_id in teachers and s in teachers[chat_id]["sections"]:
            try:
                data = text.split(",")
                for i in data:
                    q, a = i.split(":")
                    teachers[chat_id]["sections"][s]["answers"][q] = a.upper()
                await update.message.reply_text("✅ Javoblar saqlandi!")
            except:
                await update.message.reply_text("❌ 1:A,2:B,3:C formatda kiriting")
        else:
            await update.message.reply_text("❌ Bo‘lim topilmadi!")
        context.user_data["step"] = None

# ================= ADMIN BUTTONS =================

async def admin_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = update.callback_query.data
    await update.callback_query.answer()

    if data == "add_teacher":
        await update.callback_query.message.reply_text("id|Ism")
        context.user_data["step"] = "add_teacher"

    elif data == "del_teacher":
        await update.callback_query.message.reply_text("Teacher ID kiriting:")
        context.user_data["step"] = "del_teacher"

    elif data == "broadcast":
        await update.callback_query.message.reply_text("Yuboriladigan matn:")
        context.user_data["step"] = "broadcast"

# ================= TEACHER BUTTONS =================

async def teacher_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = update.callback_query.data
    chat_id = update.callback_query.message.chat.id
    await update.callback_query.answer()

    if data == "new_section":
        await update.callback_query.message.reply_text("Bo‘lim nomi:")
        context.user_data["step"] = "add_section"

    elif data == "set_answer":
        btn = [[InlineKeyboardButton(s, callback_data=f"sec_{s}")]
               for s in teachers[chat_id]["sections"]]
        await update.callback_query.message.reply_text(
            "Bo‘lim tanlang:",
            reply_markup=InlineKeyboardMarkup(btn)
        )

async def choose_sec(update: Update, context: ContextTypes.DEFAULT_TYPE):
    s = update.callback_query.data[4:]
    context.user_data["section"] = s
    await update.callback_query.message.reply_text("1:A,2:B,3:C formatda kiriting:")
    context.user_data["step"] = "set_answers"

# ================= STUDENT =================

async def menu_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = update.callback_query.data
    chat_id = update.callback_query.message.chat.id
    await update.callback_query.answer()

    if data == "start_test":
        # TESTNI 1 MARTA ISHLASHNI CHEKLASH
        if students[chat_id].get("blocked"):
            await update.callback_query.message.reply_text("❌ Siz testni faqat 1 marta ishlashingiz mumkin!")
            return

        if "teacher" not in students[chat_id]:
            if not teachers:
                await update.callback_query.message.reply_text("👨‍🏫 O‘qituvchi yo‘q!")
                return
            btn = [[InlineKeyboardButton(t["name"], callback_data=f"t_{tid}")]
                   for tid, t in teachers.items()]
            await update.callback_query.message.reply_text(
                "👨‍🏫 O‘qituvchini tanlang:",
                reply_markup=InlineKeyboardMarkup(btn)
            )
        else:
            tid = students[chat_id]["teacher"]
            sections = teachers[tid]["sections"]
            if not sections:
                await update.callback_query.message.reply_text("📁 Bo‘lim yo‘q!")
                return
            btn = []
            for s in sections:
                # Faqat ishlamagan bo‘limlarni ko‘rsatamiz
                if s not in students[chat_id].get("blocked_sections", set()):
                    btn.append([InlineKeyboardButton(s, callback_data=f"s_{s}")])
            if not btn:
                await update.callback_query.message.reply_text("❌ Barcha bo‘limlarni ishlagansiz!")
                return
            await update.callback_query.message.reply_text(
                "📁 Bo‘lim tanlang:",
                reply_markup=InlineKeyboardMarkup(btn)
            )

    elif data == "cabinet":
        st = students[chat_id]
        text = f"👤 <b>{st['name']}</b>\n\n📊 <b>Natijalar:</b>\n"
        for h in st["history"][-5:]:
            text += f"\n• {h}"
        await update.callback_query.message.reply_text(text, reply_markup=main_menu(), parse_mode="HTML")

async def choose_teacher(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    tid = int(q.data.split("_")[1])
    students[q.message.chat.id]["teacher"] = tid

    sections = teachers[tid]["sections"]
    if not sections:
        await q.message.reply_text("📁 Bo‘lim yo‘q!")
        return

    btn = [[InlineKeyboardButton(s, callback_data=f"s_{s}")]
           for s in sections]

    await q.message.reply_text("📁 Bo‘lim tanlang:", reply_markup=InlineKeyboardMarkup(btn))

async def choose_section(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    sec = q.data[2:]
    st = students[q.message.chat.id]
    st["section"] = sec
    st["answers"] = {}
    st["start"] = time.time()

    await send_question(q.message.chat.id, 1, context)

def keyboard(q):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🅰️ A", callback_data=f"{q}A"),
        InlineKeyboardButton("🅱️ B", callback_data=f"{q}B"),
        InlineKeyboardButton("🇨 C", callback_data=f"{q}C"),
        InlineKeyboardButton("🇩 D", callback_data=f"{q}D")]
    ])

async def send_question(chat_id, q_no, context):
    st = students[chat_id]
    key = teachers[st["teacher"]]["sections"][st["section"]]["answers"]

    questions = list(key.keys())
    if q_no > len(questions):
        await finish(chat_id, context)
        return

    q_id = questions[q_no-1]
    msg = await context.bot.send_message(
        chat_id,
        f"📌 <b>{q_id}-savol</b>\n\nVariantni tanlang:",
        reply_markup=keyboard(q_id),
        parse_mode="HTML"
    )
    st["last_msg"] = msg.message_id

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    chat_id = q.message.chat.id
    data = q.data
    q_no = ''.join(filter(str.isdigit, data))
    ans = data[-1]

    st = students[chat_id]
    st["answers"][q_no] = ans

    try:
        await context.bot.delete_message(chat_id, st["last_msg"])
    except:
        pass

    key = teachers[st["teacher"]]["sections"][st["section"]]["answers"]
    questions = list(key.keys())
    next_q = questions.index(q_no)+2 if q_no in questions else 1
    await send_question(chat_id, next_q, context)

async def finish(chat_id, context):
    st = students[chat_id]
    key = teachers[st["teacher"]]["sections"][st["section"]]["answers"]

    correct = sum(1 for q,a in key.items() if st["answers"].get(q)==a)
    jami=len(key)
    percent=int(correct*100/jami) if jami else 0
    sec=int(time.time()-st["start"])

    result=f"{st['section']}: {percent}% ({correct}/{jami})"
    st["history"].append(result)
    # Faqat shu bo‘limni bloklaymiz
    if "blocked_sections" not in st:
        st["blocked_sections"] = set()
    st["blocked_sections"].add(st["section"])

    text=f"""
🏁 <b>NATIJA</b>

👤 <b>{st['name']}</b>
📘 <b>{st['section']}</b>

✅ <b>To‘g‘ri:</b> {correct}
❌ <b>Xato:</b> {jami-correct}
📊 <b>Foiz:</b> {percent}%
⏱ <b>Vaqt:</b> {sec}s
"""

    await context.bot.send_message(chat_id, text, reply_markup=main_menu(), parse_mode="HTML")
    await context.bot.send_message(st["teacher"], text, parse_mode="HTML")

# ================= RUN =================

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT, text_handler))

app.add_handler(CallbackQueryHandler(admin_buttons, pattern="add_teacher|del_teacher|broadcast"))
app.add_handler(CallbackQueryHandler(teacher_buttons, pattern="new_section|set_answer"))
app.add_handler(CallbackQueryHandler(choose_sec, pattern="sec_"))

app.add_handler(CallbackQueryHandler(menu_buttons, pattern="start_test|cabinet"))
app.add_handler(CallbackQueryHandler(choose_teacher, pattern="t_"))
app.add_handler(CallbackQueryHandler(choose_section, pattern="s_"))
app.add_handler(CallbackQueryHandler(button))

print("🚀 Ishga tushdi...")
app.run_polling()