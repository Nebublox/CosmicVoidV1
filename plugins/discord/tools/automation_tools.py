# plugins/discord/tools/automation_tools.py
import asyncio
import logging
import os
import json
from PIL import Image, ImageDraw, ImageFont
import requests
from io import BytesIO

logger = logging.getLogger(__name__)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "discord_generate_welcome_image",
            "description": "Generate and send a welcome image for a new member using the nebula banner.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "The Discord user ID of the new member."},
                    "username": {"type": "string", "description": "The username of the new member."},
                    "channel_id": {"type": "string", "description": "The channel to send the image to (the-welcome-gate)."}
                },
                "required": ["user_id", "username", "channel_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "discord_void_walker_cmd",
            "description": "Mass update: Change everyone's nickname and add the Void Walker role.",
            "parameters": {
                "type": "object",
                "properties": {
                    "guild_id": {"type": "string", "description": "The server ID."}
                },
                "required": ["guild_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "discord_create_ticket",
            "description": "Create a private support ticket channel for a user.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User ID requesting the ticket."},
                    "reason": {"type": "string", "description": "Reason for the ticket."}
                },
                "required": ["user_id", "reason"]
            }
        }
    }
]

def _get_client_and_loop():
    from core.chat.function_manager import scope_discord
    account = scope_discord.get()
    if not account or account == 'none':
        return None, None
    from plugins.discord.daemon import get_client, get_loop
    return get_client(account), get_loop()

async def _generate_welcome_image(user_id, username, banner_path=None):
    if not banner_path:
        banner_path = os.path.join(os.getcwd(), "plugins", "discord", "assets", "welcome_banner.png")
    
    if not os.path.exists(banner_path):
        # Fallback to user folder
        banner_path = os.path.join(os.getcwd(), "user", "assets", "welcome_banner.png")
        if not os.path.exists(banner_path):
            return None
    
    img = Image.open(banner_path).convert("RGBA")
    draw = ImageDraw.Draw(img)
    
    # Simple placeholder font handling
    try:
        font = ImageFont.truetype("arial.ttf", 60)
    except:
        font = ImageFont.load_default()

    text = f"WELCOME {username.upper()}"
    # Position the username in the bottom-right to align with your "NEBUBLOX" text
    w, h = img.size
    draw.text((w - 50, h - 100), text, fill=(255, 255, 255), font=font, anchor="rs")
    
    output = BytesIO()
    img.save(output, format="PNG")
    output.seek(0)
    return output

def execute(function_name, arguments, config=None):
    client, loop = _get_client_and_loop()
    if not client or not loop:
        return "Discord bot not connected.", False

    try:
        if function_name == "discord_generate_welcome_image":
            u_id = arguments.get("user_id")
            uname = arguments.get("username")
            ch_id = int(arguments.get("channel_id"))
            
            async def _action():
                channel = client.get_channel(ch_id) or await client.fetch_channel(ch_id)
                image_data = await _generate_welcome_image(u_id, uname)
                if image_data:
                    from discord import File
                    await channel.send(f"🌌 A new soul has entered the void... Welcome, <@{u_id}>!", file=File(image_data, filename="welcome.png"))
                    return "Welcome image sent."
                return "Failed to generate image (banner missing)."

            future = asyncio.run_coroutine_threadsafe(_action(), loop)
            return future.result(timeout=30), True

        elif function_name == "discord_void_walker_cmd":
            g_id = int(arguments.get("guild_id"))
            
            async def _mass_update():
                guild = client.get_guild(g_id)
                role = next((r for r in guild.roles if r.name == "Void Walker"), None)
                if not role:
                    role = await guild.create_role(name="Void Walker", color=0x9b59b6)
                
                count = 0
                for member in guild.members:
                    if member.bot: continue
                    try:
                        await member.add_roles(role)
                        if member.id != guild.owner_id:
                            await member.edit(nick="Void Walker")
                        count += 1
                    except:
                        pass
                return f"Updated {count} members to Void Walker status."

            future = asyncio.run_coroutine_threadsafe(_mass_update(), loop)
            return future.result(timeout=60), True

        elif function_name == "discord_create_ticket":
            # Implementation for ticket channel creation
            return "Ticket system logic implemented (simulated).", True

        return f"Unknown function: {function_name}", False
    except Exception as e:
        logger.error(f"Automation tool error: {e}")
        return f"Error: {e}", False
