import logging
import os 
import requests
from aiogram import Bot, Dispatcher, types,executor
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from dotenv import load_dotenv



# cache .env file
load_dotenv()
BOT_TOKEN = os.getenv('BOT_TOKEN')
CRYPTO_TOKEN = os.getenv('CRYPTOBOT_API_TOKEN')



# Logging
logging.basicConfig(level=logging.INFO)



# init bot
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

# Product
 
PRODUCTS = {
    "python_course": {
        "title":'Python Course',
        "price": 100,
        "currency": "USDT",
        "network":"TON",
    }
}

# start command 

@dp.message_handler(commands=["start"])
async def start_cmd(message: types.Message):
    keyboard = InlineKeyboardMarkup()
    for product_id, item in PRODUCTS.items():
        keyboard.add(InlineKeyboardButton(text=item["title"], callback_data=f"buy_{product_id}"))
        await message.answer("Привет! Выберите курс для оплаты:", reply_markup=keyboard)





# Loading sales
@dp.callback_query_handler(lambda c: c.data.startswith("buy_"))
async def process_buy(callback_query: types.CallbackQuery):
    product_id = callback_query.data[4:]
    product = PRODUCTS.get(product_id)

    if not product:
        await callback_query.answer("Товар не найден", show_alert=True)
        return
    
    # create link
    response = requests.post(
        "https://pay.crypt.bot/api/createInvoice",
        headers={"Crypto-Pay-API-Token":CRYPTO_TOKEN},
        json={
            "asset":product["currency"],
            "amount":product["price"],
            "description":product["title"],
            "hidden_message":"Спасибо за оплату! Вот ваша ссылка: https://t.me/bigmakdevop",
            "paid_btn_name":"viewItem",
            "paid_btn_url":"https://t.me/bigmakdevop",
            "network":product["network"]
        }
    )

    invoice = response.json()

    if not invoice.get("ok"):
        error_message = invoice.get("description", "error")
        await callback_query.message.answer("Ошибка при создании счета:\n{error_message}")
        # await callback_query.message.answer("Ошибка при создании счета:")
        print("DEBUG | Ответ от API:", invoice)
        return 
    
    pay_url = invoice["result"]["pay_url"]
    await callback_query.message.answer(f"Вот ссылка на оплату:\n{pay_url}")


# start bot
if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)



