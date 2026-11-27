import os, io, threading
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from PIL import Image
from flask import Flask

TOKEN = "9096972925:AAF8d_I71aDmJO54R0Pi6txmQaL3JMlFQzM"
app_flask = Flask(__name__)
@app_flask.route('/')
def home():
    return "Bot DISCOUNTESS nyala!"

async def ambil(update):
    if update.message.photo:
        return update.message.photo[-1]
    return None

def logo_bersih():
    logo = Image.open("logo.jpg").convert("RGBA")
    data = logo.getdata()
    baru = []
    for r,g,b,a in data:
        if r>235 and g>235 and b>235:
            baru.append((255,255,255,0))
        else:
            baru.append((r,g,b,a))
    logo.putdata(baru)
    bb = logo.split()[3].getbbox()
    return logo.crop(bb) if bb else logo

async def setlogo(update, context):
    f = await ambil(update)
    if not f:
        await update.message.reply_text("Kirim foto logo + /setlogo")
        return
    p = await f.get_file()
    bio = io.BytesIO()
    await p.download_to_memory(bio)
    open("logo.jpg","wb").write(bio.getvalue())
    await update.message.reply_text("Logo kesimpen!")

async def wm(update, context):
    f = await ambil(update)
    if not f:
        await update.message.reply_text("Kirim foto + /wm")
        return
    if not os.path.exists("logo.jpg"):
        await update.message.reply_text("Kirim logo dulu pake /setlogo")
        return
    p = await f.get_file()
    bio = io.BytesIO()
    await p.download_to_memory(bio)
    bio.seek(0)
    img = Image.open(bio).convert("RGBA")
    w,h = img.size
    logo = logo_bersih()
    lw = int(w/7)
    lh = int(logo.size[1]*lw/logo.size[0])
    logo = logo.resize((lw,lh), Image.LANCZOS)
    al = logo.split()[3].point(lambda x: int(x*0.45))
    logo.putalpha(al)
    big = Image.new("RGBA",(w*2,h*2),(0,0,0,0))
    for y in range(0,h*2,lh+120):
        off = (y//(lh+120)%2)*((lw+80)//2)
        for x in range(-lw,w*2,lw+80):
            big.paste(logo,(x+off,y),logo)
    big = big.rotate(-30,resample=Image.BICUBIC,center=(w,h))
    ov = big.crop((w//2,h//2,w//2+w,h//2+h))
    out = io.BytesIO()
    Image.alpha_composite(img,ov).convert("RGB").save(out,format="JPEG",quality=95)
    out.seek(0)
    await update.message.reply_photo(photo=out)

def run_bot():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("setlogo",setlogo))
    app.add_handler(CommandHandler("wm",wm))
    app.add_handler(MessageHandler(filters.PHOTO & filters.CaptionRegex(r"^/setlogo"),setlogo))
    app.add_handler(MessageHandler(filters.PHOTO & filters.CaptionRegex(r"^/wm"),wm))
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port)
