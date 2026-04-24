import discord
from groq import Groq
from discord.ext import commands
from collections import deque
import os

# سحب المفاتيح من إعدادات السيرفر (للأمان)
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
GROQ_API_KEY = os.getenv('GROQ_API_KEY')

client = Groq(api_key=GROQ_API_KEY)
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

user_memory = {}

@bot.event
async def on_ready():
    print(f'✅ البوت يعمل الآن: {bot.user}')

@bot.event
async def on_message(message):
    if message.author == bot.user: return
    if bot.user.mentioned_in(message) or isinstance(message.channel, discord.DMChannel):
        async with message.channel.typing():
            try:
                user_id = message.author.id
                user_input = message.content.replace(f'<@{bot.user.id}>', '').strip() or 'هلا'
                if user_id not in user_memory:
                    user_memory[user_id] = deque(maxlen=10)
                user_memory[user_id].append({'role': 'user', 'content': user_input})
                chat_completion = client.chat.completions.create(
                    messages=list(user_memory[user_id]),
                    model='llama-3.3-70b-versatile',
                )
                answer = chat_completion.choices[0].message.content
                user_memory[user_id].append({'role': 'assistant', 'content': answer})
                await message.reply(answer[:2000])
            except Exception as e:
                await message.reply(f'❌ خطأ: {str(e)}')

bot.run(DISCORD_TOKEN)
