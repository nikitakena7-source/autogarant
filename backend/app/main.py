import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from aiogram import Bot, Dispatcher, types
from aiogram.fsm.storage.memory import MemoryStorage

from .background import start_scheduler
from .routers import auth, wallet, deals, admin
from bot.bot import dp, bot

# Роутеры бота уже подключены в bot/bot.py

@asynccontextmanager
async def lifespan(app: FastAPI):
    # При запуске
    webhook_url = os.getenv("WEBHOOK_URL")
    if webhook_url:
        await bot.set_webhook(url=f"{webhook_url}/telegram/webhook")
    start_scheduler()
    yield
    # При выключении
    await bot.delete_webhook()
    await bot.session.close()

app = FastAPI(title="AutoGarant API", lifespan=lifespan)

# Webhook эндпоинт для Telegram
@app.post("/telegram/webhook")
async def telegram_webhook(request: Request):
    update = types.Update.model_validate(await request.json(), context={"bot": bot})
    await dp.feed_update(bot, update)

# API роутеры
app.include_router(auth.router, prefix="/api")
app.include_router(wallet.router, prefix="/api")
app.include_router(deals.router, prefix="/api")
app.include_router(admin.router, prefix="/api")

@app.get("/health")
async def health():
    return {"status": "ok"}
