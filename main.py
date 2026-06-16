import discord
import os
from dotenv import load_dotenv
from groq import Groq
load_dotenv()
token = os.getenv('DISCORD_TOKEN')
groq_client = Groq(api_key=os.getenv('GROQ_API_KEY'))
intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)

conversation_history = {}

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}')

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if bot.user in message.mentions:
        user_id = message.author.id
        prompt = message.content.replace(bot.user.mention, "").strip()

        if not prompt:
            await message.reply("Could you repeat that?")
            return

        if user_id not in conversation_history:
            conversation_history[user_id] = []

        conversation_history[user_id].append({
            "role": "user",
            "content": prompt
        })

        if len(conversation_history[user_id]) > 20:
            conversation_history[user_id] = conversation_history[user_id][-20:]

        try:
            async with message.channel.typing():
                response = groq_client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a helpful assistant. Keep replies under 60 words."
                        }
                    ] + conversation_history[user_id]
                )

            reply = response.choices[0].message.content

            conversation_history[user_id].append({
                "role": "assistant",
                "content": reply
            })

            await message.reply(reply)

        except Exception as e:
            await message.reply("something went wrong, try again")
            print(f"Error: {e}")

bot.run(token)