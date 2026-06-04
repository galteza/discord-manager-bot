import discord
from discord.ext import commands
import os
import yaml  # Swapped json for yaml
from pathlib import Path

# ==== YAML LOADER PARAMETERS + FUNCTIONS ====



current_dir = Path(__file__).resolve().parent
DATA_FILE = current_dir.parent / "configs" / "teams.yaml"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            # safe_load is standard for loading data safely
            return yaml.safe_load(f) or {}
    return {}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        # allow_unicode=True ensures Japanese text is saved nicely, not as raw hex codes
        yaml.safe_dump(data, f, default_flow_style=False, allow_unicode=True)

# ==== TEAM BUILDER CODE ====

class BuildTeam(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.data = load_data()
    
    def get_guild_data(self, guild_id):
        if str(guild_id) not in self.data:
            self.data[str(guild_id)] = {}
        return self.data[str(guild_id)]

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def setup_team(self, ctx, team_role: str, desc: str = None):
        """
        Usage: !setup_team "DevFest 2026 Organizing Team" "Planning our flagship developer event!"
        """
        try:
            await ctx.message.delete()
        except discord.Forbidden:
            print("Bot doesn't have permission to delete messages.")

        guild = ctx.guild
        guild_id = guild.id

        # 1. AUTOMATED ROLE CREATION / FETCHING
        role = discord.utils.get(guild.roles, name=team_role)
        if not role:
            role = await guild.create_role(
                name=team_role, 
                color=discord.Color.blue(), 
                mentionable=True,
                reason=f"GDGOC Team Generation Command for {team_role}"
            )

        # 2. CHANNEL & CATEGORY SECURITY PERMISSIONS
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            role: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            guild.me: discord.PermissionOverwrite(view_channel=True)
        }

        # 3. AUTOMATED CATEGORY & CHANNELS GENERATION
        category_name = f"👥 {team_role}"
        category = await guild.create_category(name=category_name, overwrites=overwrites)

        await guild.create_text_channel(name="📢-announcements", category=category)
        await guild.create_text_channel(name="💬-general-chat", category=category)
        await guild.create_voice_channel(name="🔊-voice-hq", category=category)

        # 4. POST INTERACTIVE JOIN EMBED PANEL
        embed = discord.Embed(
            title=f"Join Team: {team_role}",
            description=(
                f"{desc}\n\n"
                "**How to Join:**\n"
                "React with ✅ below to join this organizing committee! "
                "Doing so automatically grants you the role and unlocks the private workspace category channels.\n\n"
                "✅をタップするとチームのロールが付与され、専用のプライベートカテゴリーが解放されます！"
            ),
            color=discord.Color.google_blue()
        )
        
        msg = await ctx.send(embed=embed)
        await msg.add_reaction("✅")

        # 5. UPDATE PERSISTENT STATE STORAGE (YAML)
        self.get_guild_data(guild_id)
        self.data[str(guild_id)][str(msg.id)] = {
            "team_name": team_role,
            "description": desc,
            "role_id": role.id,
            "category_id": category.id
        }
        save_data(self.data)


    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        guild_id = payload.guild_id
        message_id = payload.message_id
        guild = self.bot.get_guild(guild_id)

        if (str(guild_id) not in self.data or str(message_id) not in self.data[str(guild_id)]):
            return
        
        member = guild.get_member(payload.user_id) or await guild.fetch_member(payload.user_id)
        if member.bot:
            return

        if str(payload.emoji) == "✅":
            stored_team = self.data[str(guild_id)][str(payload.message_id)]
            role_id = stored_team.get("role_id")
            
            if role_id:
                role = guild.get_role(role_id)
            else:
                role = discord.utils.get(guild.roles, name=stored_team["team_name"])
                
            if role:
                await member.add_roles(role)

    @commands.Cog.listener()
    async def on_raw_reaction_remove(self, payload):
        guild_id = payload.guild_id
        guild = self.bot.get_guild(guild_id)

        if (str(guild_id) not in self.data or str(payload.message_id) not in self.data[str(guild_id)]):
            return
        
        member = guild.get_member(payload.user_id) or await guild.fetch_member(payload.user_id)
        if member.bot:
            return
        
        if str(payload.emoji) == "✅":
            stored_team = self.data[str(guild_id)][str(payload.message_id)]
            role_id = stored_team.get("role_id")
            
            if role_id:
                role = guild.get_role(role_id)
            else:
                role = discord.utils.get(guild.roles, name=stored_team["team_name"])
                
            if role and role in member.roles:
                await member.remove_roles(role)
        
async def setup(bot):
    await bot.add_cog(BuildTeam(bot))