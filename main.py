import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
import logging

from discord import app_commands

import threading
from flask import Flask, jsonify


"""
This starts up a bot that manages a Discord bot with the following features:
1. User authentication/verification
2. User introduction requirement
3. Choosing roles from a specific channel
4. Making messages for event organizing teams
"""

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ==== DUMMY WEB SERVER FOR RENDER ====
app = Flask('')

@app.route('/health')
def health():
    return jsonify({"status": "healthy", "message": "GDGOC Bot is fully operational"}), 200

def run_web_server():
    port = int(os.getenv("PORT", 3000))
    app.run(host='0.0.0.0', port=port)

# ==== STARTUP BOT ====

@bot.event
async def on_ready():
    print(f"✅ Time to enter, {bot.user}!")

@bot.event
async def on_message(message):
    print(f"\n--- NEW MESSAGE DETECTED ---")
    print(f"Author: {message.author} (Bot? {message.author.bot})")
    print(f"Channel: {message.channel}")
    print(f"Content: '{message.content}'")
    
    # REQUIRED: If we intercept on_message, we MUST tell the bot to process commands
    await bot.process_commands(message)

@bot.event
async def on_command_error(ctx, error):
    print(f"\n🚨 COMMAND ERROR TRIGGERED 🚨")
    print(f"Command Attempted: {ctx.message.content}")
    print(f"Error Type: {type(error)}")
    print(f"Error Details: {error}")


# ==== COG LOADING ======
initial_cogs = [
    "cogs.verification",
    "cogs.roles",
    "cogs.teams",
]

async def load_cogs():
    for cog in initial_cogs:
        try:
            await bot.load_extension(cog)
            print(f"✅ {cog} has been loaded")
        except Exception as e:
            print(f"❌ {cog} failed to load: {e}")

async def setup_hook():
    await load_cogs()

# Explicitly assign your function to the bot's startup process
bot.setup_hook = setup_hook

@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    print(f"\n🚨 INTERACTION CRASHED 🚨")
    print(f"User: {interaction.user}")
    print(f"Error Type: {type(error)}")
    print(f"Error Details: {error}")
    
    # Try to tell the user what happened, if the interaction hasn't expired
    if not interaction.response.is_done():
        await interaction.response.send_message(f"An error occurred: {error}", ephemeral=True)

if __name__ == "__main__":
    print("🌐 Starting background health-check web server...")
    threading.Thread(target=run_web_server, daemon=True).start()
    
    bot.run(TOKEN, log_handler=handler, log_level=logging.DEBUG)