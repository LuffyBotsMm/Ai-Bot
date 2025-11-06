import os
import openai
import telebot
from flask import Flask, request

# === Environment variables (set these in Choreo, not here) ===
TELEGRAM_TOKEN = os.environ.get("8527425057:AAGAT-obia4Ae6EUtDNGSDg_Rmiu-CRFV6M")
OPENAI_API_KEY = os.environ.get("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")
WEBHOOK_URL = os.environ.get("https://fcb8d9ce-059c-4f19-adfa-e6dc727dd1a5-dev.e1-us-east-azure.choreoapis.dev/default/lb-mm-bot/v1.0")
CHANNEL_USERNAME = "@EscrowMoon"  # Channel to check membership

# === Initialize clients ===
bot = telebot.TeleBot(TELEGRAM_TOKEN)
openai.api_key = OPENAI_API_KEY
app = Flask(__name__)

# === Function: Check if a user is a member of the channel ===
def is_member(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception:
        return False

# === Webhook for Telegram ===
@app.route(f"/{TELEGRAM_TOKEN}", methods=["POST"])
def webhook():
    update = telebot.types.Update.de_json(request.data.decode("utf-8"))
    bot.process_new_updates([update])
    return "OK", 200

# === Start command ===
@bot.message_handler(commands=["start"])
def start(message):
    user_id = message.from_user.id
    if is_member(user_id):
        bot.reply_to(
            message,
            "✅ *Welcome!* You now have full access to ChatGPT-5 AI.\n\nType anything to begin chatting.",
            parse_mode="Markdown"
        )
    else:
        bot.send_message(
            message.chat.id,
            "⚠️ *𝗠𝘂𝘀𝘁 𝗝𝗼𝗶𝗻  @EscrowMoon  𝘁𝗼 𝗔𝗰𝗰𝗲𝘀𝘀 𝗕𝗼𝘁*\n\nJoin the channel first, then press /start again.",
            parse_mode="Markdown"
        )

# === Chat handler (GPT-5 AI) ===
@bot.message_handler(func=lambda msg: True)
def chat_with_gpt(msg):
    user_id = msg.from_user.id

    # Check channel membership first
    if not is_member(user_id):
        bot.send_message(
            msg.chat.id,
            "🚫 *𝗠𝘂𝘀𝘁 𝗝𝗼𝗶𝗻  @EscrowMoon  𝘁𝗼 𝗔𝗰𝗰𝗲𝘀𝘀 𝗕𝗼𝘁*\n\nPlease join the channel and type /start again.",
            parse_mode="Markdown"
        )
        return

    try:
        completion = openai.ChatCompletion.create(
            model="gpt-5",  # Fallback: "gpt-4o" if GPT-5 unavailable
            messages=[{"role": "user", "content": msg.text}]
        )
        reply = completion.choices[0].message["content"]
        bot.reply_to(msg, reply)
    except Exception as e:
        bot.reply_to(msg, f"Error: {str(e)}")

# === Root route for Choreo health check ===
@app.route("/", methods=["GET"])
def index():
    return "ChatGPT-5 Telegram Bot Active ✅", 200

# === Start webhook server ===
if __name__ == "__main__":
    bot.remove_webhook()
    bot.set_webhook(url=f"{WEBHOOK_URL}/{TELEGRAM_TOKEN}")
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
