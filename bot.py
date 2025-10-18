from flask import Flask
from threading import Thread
import discord
from discord.ext import commands
import json
import random
import os
import math
import re

# ====== إعداد السيرفر البسيط ======
app = Flask('')

@app.route('/')
def home():
    return "🪄 The Ministry of Magic bot is alive!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# ====== إعداد بوت ديسكورد ======
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ====== شانيل مسموح للبوت ======
ALLOWED_CHANNEL_ID = 1428347525445845144  # ضع هنا ID الشانيل الصحيح

# ====== تحميل بيانات المحفظة ======
if os.path.exists("wallet.json"):
    with open("wallet.json", "r") as f:
        wallet = json.load(f)
else:
    wallet = {}

def save_wallet():
    with open("wallet.json", "w") as f:
        json.dump(wallet, f, indent=4)

# ====== أحداث البوت ======
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")

# ====== كوماند balance (Embed واحد) ======
@bot.command()
async def balance(ctx):
    if ctx.channel.id != ALLOWED_CHANNEL_ID:
        await ctx.send("❌ البوت مسموح له يكتب في شانيل معين فقط!")
        return

    user_id = str(ctx.author.id)
    if user_id not in wallet:
        wallet[user_id] = {"galleon": 0, "sickle": 0, "knut": 0}
        save_wallet()

    user_wallet = wallet[user_id]
    galleons = user_wallet.get("galleon", 0)
    sickles = user_wallet.get("sickle", 0)
    knuts = user_wallet.get("knut", 0)

    embed = discord.Embed(
        title=f"🏦 رصيدك فى بنك جراننجوتس",
        description=f"مرحباً {ctx.author.display_name}، إليك رصيدك الحالي:",
        color=0xFFD700  # لون رئيسي للEmbed
    )

    # إضافة العملات في Embed واحد، كل عملة بنفس الشكل لكن بألوان رمزية مختلفة
    embed.add_field(name="🪙 جاليونات", value=f"**{galleons}**", inline=True)
    embed.add_field(name="💵 سكّالات", value=f"**{sickles}**", inline=True)
    embed.add_field(name="🧾 نوتات", value=f"**{knuts}**", inline=True)

    embed.set_footer(text="وزارة السحر البريطانية ✨")
    await ctx.send(embed=embed)

# ====== كوماند work ======
@bot.command()
@commands.cooldown(1, 3600, commands.BucketType.user)
async def work(ctx):
    if ctx.channel.id != ALLOWED_CHANNEL_ID:
        await ctx.send("❌ البوت مسموح له يكتب في شانيل معين فقط!")
        return

    user_id = str(ctx.author.id)
    if user_id not in wallet:
        wallet[user_id] = {"galleon": 0, "sickle": 0, "knut": 0}

    phrases = [
        "📜 حضرت اجتماع مع دمبلدور لمناقشة حماية المدرسة.",
        "🧙‍♂️ شاركت في تدريب عصابات الفوضى مع هاري وهيرميون.",
        "🐉 أشرفت على تدريب تنين في الحظيرة السحرية.",
        "⚡ أصدرت تعويذة مانعة للظلام في القاعات الرئيسية.",
        "🏛️ استقبلت وفد من هوجورتس لمناقشة السحر المتقدم.",
        "🦉 سلمت رسالة مهمة عبر بومة هوجورتس.",
        "🧪 حضرت درس تحضير جرعات مع سنيب.",
        "🔮 رأيت رؤيا غامضة في كرة كريستال دمبلدور.",
        "🗝️ فتحت غرفة سرية بحثاً عن أسرار مدرسية.",
        "🎓 منحت شهادة شرفية للسحرة المتميزين في هوجورتس."
    ]

    galleon_reward = random.randint(1, 3)
    sickle_reward = random.randint(0, 5)
    knut_reward = random.randint(0, 20)

    wallet[user_id]["galleon"] += galleon_reward
    wallet[user_id]["sickle"] += sickle_reward
    wallet[user_id]["knut"] += knut_reward
    save_wallet()

    msg = random.choice(phrases)
    await ctx.send(f"{msg}\n💰 كسبت **{galleon_reward} جاليون**، 💵 **{sickle_reward} سكّالات**، 🧾 **{knut_reward} نوتات**!")

@work.error
async def work_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        seconds = math.ceil(error.retry_after)
        minutes, sec = divmod(seconds, 60)
        await ctx.send(f"⏳ لازم تستنى قبل ما تستخدم **work** تانى!\n🕒 متبقي: {minutes} دقيقة و {sec} ثانية.")
    else:
        raise error

# ====== كوماند تصفير كل الحسابات ======
@bot.command()
@commands.has_permissions(administrator=True)
async def reset_wallet(ctx):
    global wallet
    wallet = {}
    save_wallet()
    await ctx.send("⚡ تم تصفير كل الحسابات في بنك جراننجوتس!")

# ====== كوماند تصفير مستخدم واحد ======
@bot.command()
@commands.has_permissions(administrator=True)
async def reset_user(ctx, member: discord.Member):
    user_id = str(member.id)
    if user_id in wallet:
        wallet[user_id] = {"galleon": 0, "sickle":0, "knut":0}
        save_wallet()
        await ctx.send(f"🪙 تم تصفير حساب {member.display_name}!")
    else:
        await ctx.send("❌ هذا المستخدم ليس لديه حساب.")

# ====== كوماند إضافة رصيد باستخدام اختصارات العملات (g, s, n) ======
@bot.command()
@commands.has_permissions(administrator=True)
async def add_money(ctx, member: discord.Member, *args):
    user_id = str(member.id)
    if user_id not in wallet:
        wallet[user_id] = {"galleon":0, "sickle":0, "knut":0}

    galleon = 0
    sickle = 0
    knut = 0

    for arg in args:
        match = re.match(r"(\d+)([gsn])", arg.lower())
        if match:
            amount, coin = match.groups()
            amount = int(amount)
            if coin == "g":
                galleon += amount
            elif coin == "s":
                sickle += amount
            elif coin == "n":
                knut += amount

    wallet[user_id]["galleon"] += galleon
    wallet[user_id]["sickle"] += sickle
    wallet[user_id]["knut"] += knut
    save_wallet()

    await ctx.send(f"💰 تم إضافة **{galleon} جاليون، {sickle} سكّالات، {knut} نوتات** إلى حساب {member.display_name}!")

# ====== تشغيل السيرفر والبوت ======
keep_alive()
import os
TOKEN = os.getenv("DISCORD_TOKEN")
 # ضع توكن البوت الحقيقي
