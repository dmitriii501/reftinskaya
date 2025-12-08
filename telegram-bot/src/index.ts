import { Telegraf } from 'telegraf'
import dotenv from 'dotenv'

dotenv.config()

const bot = new Telegraf(process.env.TELEGRAM_BOT_TOKEN || '')

// Команда /start
bot.start((ctx) => {
  ctx.reply('Добро пожаловать в систему управления персоналом Рефтинская!')
})

// Команда /help
bot.help((ctx) => {
  ctx.reply('Доступные команды:\n/start - Начать работу\n/help - Помощь')
})

// Запуск бота
bot.launch()

// Graceful stop
process.once('SIGINT', () => bot.stop('SIGINT'))
process.once('SIGTERM', () => bot.stop('SIGTERM'))

console.log('Telegram bot started...')

