import logging
from datetime import datetime
import pandas as pd
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import requests
from io import StringIO

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = "8178402864:AAEoRj9H9AhVoltmRjecOA34SFEfDmmKSm8"
SHEETS_ID = "1akQDjUaPvcS5eX_c-3M8sMI4QiCC_f6CFJ6RU3PZTF0"

def sheets_oku():
    try:
        csv_url = f"https://docs.google.com/spreadsheets/d/{SHEETS_ID}/export?format=csv"
        response = requests.get(csv_url, timeout=10)
        df = pd.read_csv(StringIO(response.text))
        return df
    except:
        return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_text(f"👋 Selam {user.first_name}! Bot çalışıyor!")

async def bugun(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        df = sheets_oku()
        if df is None:
            await update.message.reply_text("❌ Sheets hatası")
            return
        
        bugun_tarih = datetime.now().strftime("%d.%m.%Y")
        
        if len(df.columns) >= 4:
            tarihler = df.iloc[:, 0].astype(str).str.strip()
            bugun_vardiyalar = df[tarihler == bugun_tarih]
            
            if bugun_vardiyalar.empty:
                await update.message.reply_text(f"📭 Bugün ({bugun_tarih}) vardiya yok.")
                return
                
            mesaj = f"📅 BUGÜN ({bugun_tarih})\n\n"
            for _, row in bugun_vardiyalar.iterrows():
                mesaj += f"👤 {row.iloc[1]}\n"
                mesaj += f"   ⏰ {row.iloc[2]} - {row.iloc[3]}\n\n"
                
            await update.message.reply_text(mesaj)
        else:
            await update.message.reply_text("❌ Sheets formatı yanlış")
            
    except:
        await update.message.reply_text("❌ Hata")

async def test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✅ Bot çalışıyor!")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bugun", bugun))
    app.add_handler(CommandHandler("test", test))
    print("🤖 Bot başlatılıyor...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
