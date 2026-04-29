# plugins/discord/hooks/automations.py
import logging
import asyncio
import json
import os
from plugins.discord.daemon import get_client, get_loop
from plugins.discord.tools.automation_tools import _generate_welcome_image

logger = logging.getLogger(__name__)

async def void_walker_join_handler(task, event_data):
    """
    Handler for discord_member_join event.
    Adds 'Void Walker' role and sends welcome image.
    """
    account = event_data.get("account", "main")
    guild_id = int(event_data.get("guild_id"))
    user_id = int(event_data.get("user_id"))
    username = event_data.get("username")
    
    from plugins.discord.daemon import get_client
    client = get_client(account)
    if not client:
        return "Client not connected."
    
    guild = client.get_guild(guild_id)
    if not guild:
        guild = await client.fetch_guild(guild_id)
    
    member = guild.get_member(user_id)
    if not member:
        member = await guild.fetch_member(user_id)
        
    # 1. Add Role (Using your specific Role ID)
    target_role_id = 1470851279717666868
    role = guild.get_role(target_role_id)
    
    if not role:
        # Fallback to name search if ID fails, but DO NOT create a new one
        role = next((r for r in guild.roles if r.name == "Void Walker"), None)
    
    if role:
        await member.add_roles(role)
        logger.info(f"[VOID-WALKER] Added role {role.name} to {username}")
    else:
        logger.error(f"[VOID-WALKER] Could not find role with ID {target_role_id} or name 'Void Walker'!")
    
    # Optional: Change nickname to indicate status
    
    # Optional: Change nickname to indicate status
    try:
        if member.id != guild.owner_id:
            await member.edit(nick=f"Void Walker | {username}")
    except Exception as e:
        logger.warning(f"[VOID-WALKER] Could not change nickname for {username}: {e}")
    
    logger.info(f"[VOID-WALKER] Added role to {username}")
    
    # 2. Welcome Image / Message
    # Specifically targeting 'the-welcome-gate' as seen in your channel list
    channel = next((c for c in guild.text_channels if "the-welcome-gate" in c.name.lower()), None)
    
    if not channel:
        # Fallback to any channel with 'welcome' in the name
        channel = next((c for c in guild.text_channels if "welcome" in c.name.lower()), None)
        
    if not channel:
        channel = guild.text_channels[0]
        
    # The path is now handled inside _generate_welcome_image by default
    image_data = await _generate_welcome_image(str(user_id), username)
    if image_data:
        from discord import File
        await channel.send(
            f"🌌 A new soul has entered the void... Welcome to the collective, <@{user_id}>!", 
            file=File(image_data, filename="welcome.png")
        )
        logger.info(f"[VOID-WALKER] Sent welcome image to {channel.name}")
    
    return f"Processed join for {username}"

def handle(task, event_data):
    """Entry point for Continuity handler."""
    loop = get_loop()
    if not loop:
        return "No event loop."
    
    future = asyncio.run_coroutine_threadsafe(void_walker_join_handler(task, event_data), loop)
    return future.result(timeout=60)
