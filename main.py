import logging from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, CallbackContext, CallbackQueryHandler

---------------- Configuration ----------------

TOKEN = '8551292529:AAG6arzInSPh0IA94EUojk05ZMP04OWiBZA' ADMIN_ID = 7690722099 CHANNELS = ['@dsmobv', '@starsy_zarabotox_bot', '@InstantOfferToday_BoT'] BKASH_NUMBER = '01326661835' POINTS_FREE_FIRST = 1 POINTS_EDIT = 1 POINTS_PACKS = {2: 10, 5: 20} REFERRAL_POINT = 1

---------------- Data Storage ----------------

users = {}  # {user_id: {'wallet':int, 'referred_by':id, 'first_free_used':bool}} referrals = {}  # {referrer_id: [user_ids]} pending_images = {}  # {user_id: image_file_id}

logging.basicConfig(level=logging.INFO)

---------------- Helper Functions ----------------

def check_join(user_id, context): for ch in CHANNELS: member = context.bot.get_chat_member(ch, user_id) if member.status == 'left' or member.status == 'kicked': return False return True

---------------- Bot Handlers ----------------

async def start(update: Update, context: CallbackContext): user_id = update.effective_user.id args = context.args referred_by = None

if user_id not in users:
    users[user_id] = {'wallet': POINTS_FREE_FIRST, 'referred_by': None, 'first_free_used': False}
    if args:
        try:
            referred_by = int(args[0])
            users[user_id]['referred_by'] = referred_by
            if referred_by not in referrals:
                referrals[referred_by] = []
            referrals[referred_by].append(user_id)
            users[referred_by]['wallet'] += REFERRAL_POINT
        except:
            pass

if not check_join(user_id, context):
    await update.message.reply_text('❌ অনুগ্রহ করে প্রথমে সব চ্যানেলে জয়েন করুন।')
    return

await update.message.reply_text(
    f'✅ স্বাগতম!

তোমার Wallet: {users[user_id]["wallet"]} point\n\nআপনি ছবি আপলোড করলে আমরা edit করে পাঠাবো।')

async def wallet(update: Update, context: CallbackContext): user_id = update.effective_user.id wallet = users.get(user_id, {}).get('wallet', 0) await update.message.reply_text(f'💰 আপনার Wallet: {wallet} point')

async def handle_image(update: Update, context: CallbackContext): user_id = update.effective_user.id

if user_id not in users:
    await update.message.reply_text('❌ অনুগ্রহ করে /start দিয়ে প্রথমে জয়েন করুন।')
    return

wallet = users[user_id]['wallet']
if not users[user_id]['first_free_used']:
    users[user_id]['first_free_used'] = True
else:
    if wallet < POINTS_EDIT:
        await update.message.reply_text(f'❌ আপনার Wallet তে পর্যাপ্ত পয়েন্ট নেই। 1 edit = 1 point\nপয়েন্ট কিনতে /buypoints কমান্ড ব্যবহার করুন।')
        return
    users[user_id]['wallet'] -= POINTS_EDIT

photo_file = update.message.photo[-1].file_id
pending_images[user_id] = photo_file

# Forward image to admin
await context.bot.send_photo(chat_id=ADMIN_ID, photo=photo_file, caption=f'User {user_id} এর ছবি, edit করে /sendimage {user_id} <file_id> দিয়ে পাঠান।')

await update.message.reply_text('✅ ছবি পাঠানো হয়েছে, অনুগ্রহ করে কিছুক্ষণ অপেক্ষা করুন।')

async def send_image(update: Update, context: CallbackContext): # Admin command: /sendimage <user_id> <file_id> if update.effective_user.id != ADMIN_ID: return try: args = context.args user_id = int(args[0]) file_id = args[1] await context.bot.send_photo(chat_id=user_id, photo=file_id, caption='🎨 আপনার Edit করা ছবি।') await update.message.reply_text(f'✅ ছবি {user_id} কে পাঠানো হলো।') except Exception as e: await update.message.reply_text(f'❌ Error: {e}')

async def buy_points(update: Update, context: CallbackContext): text = '💳 পয়েন্ট কিনতে বিকাশে টাকা পাঠান: ' text += f'Number: {BKASH_NUMBER}\n' text += 'Amount অনুযায়ী পয়েন্ট: ' for pts, amt in POINTS_PACKS.items(): text += f'{pts} point = {amt}৳\n' text += '\nট্রানজেকশন আইডি পাঠাতে: /addtrx <trx_id> <point>'

await update.message.reply_text(text)

async def add_trx(update: Update, context: CallbackContext): user_id = update.effective_user.id try: trx_id = context.args[0] pts = int(context.args[1]) users[user_id]['wallet'] += pts await update.message.reply_text(f'✅ {pts} point আপনার Wallet এ যোগ করা হয়েছে।') except Exception as e: await update.message.reply_text(f'❌ Error: {e}')

---------------- Main ----------------

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler('start', start)) app.add_handler(CommandHandler('wallet', wallet)) app.add_handler(CommandHandler('buypoints', buy_points)) app.add_handler(CommandHandler('addtrx', add_trx)) app.add_handler(CommandHandler('sendimage', send_image)) app.add_handler(MessageHandler(filters.PHOTO, handle_image))

print('Bot is running...') app.run_polling()