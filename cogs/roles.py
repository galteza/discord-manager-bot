import discord
from discord.ext import commands

class UniRoleSelect(discord.ui.Select):
    """Dropdown menu for University / Affiliation (Single Choice)"""
    def __init__(self, role_mapping: dict):
        self.role_mapping = role_mapping
        
        # Define the university options
        options = [
            discord.SelectOption(label="Nagoya University / 名古屋大学", value="meidai", description="Nagoya University students", emoji="🏫"),
            discord.SelectOption(label="Nagoya Inst. of Technology / 名古屋工業大学", value="meikoudai", description="NITech students", emoji="🛠️"),
            discord.SelectOption(label="Nanzan University / 南山大学", value="nanzan", description="Nanzan University students", emoji="⛪"),
            discord.SelectOption(label="Meijo University / 名城大学", value="meijo", description="Meijo University students", emoji="📐"),
            discord.SelectOption(label="Chukyo University / 中京大学", value="chukyo", description="Chukyo University students", emoji="🏃"),
            discord.SelectOption(label="Other in Nagoya / 名古屋市内のその他大学", value="other_nagoya", description="Other universities located in Nagoya", emoji="📍"),
            discord.SelectOption(label="Outside Nagoya / 名古屋国外・その他", value="outside_nagoya", description="Universities outside Nagoya / Guests", emoji="🌏"),
        ]
        
        super().__init__(
            placeholder="Select your University / 大学を選択...",
            min_values=1,
            max_values=1,  # Single choice configuration
            options=options,
            custom_id="select_uni_roles"
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        guild = interaction.guild
        member = interaction.user
        
        selected_value = self.values[0]
        roles_to_add = []
        roles_to_remove = []

        # Loop through your mapping to swap university roles cleanly
        for key, role_id in self.role_mapping.items():
            role = guild.get_role(role_id)
            if not role:
                continue
                
            if key == selected_value:
                if role not in member.roles:
                    roles_to_add.append(role)
            else:
                # Remove any previous university roles so they don't hoard multiple uni tags
                if role in member.roles:
                    roles_to_remove.append(role)

        if roles_to_remove:
            await member.remove_roles(*roles_to_remove)
        if roles_to_add:
            await member.add_roles(*roles_to_add)

        await interaction.followup.send("Your university affiliation has been updated! 大学を設定しました！", ephemeral=True)


class TechRoleSelect(discord.ui.Select):
    """Dropdown menu for Technical Specializations"""
    def __init__(self, role_mapping: dict):
        self.role_mapping = role_mapping
        
        # Define the dropdown layout options
        options = [
            discord.SelectOption(label="AI / Machine Learning", value="ai_ml", description="Gemini, TensorFlow, Data Science", emoji="🤖"),
            discord.SelectOption(label="Web Development", value="web_dev", description="Angular, React, Firebase, Next.js", emoji="🌐"),
            discord.SelectOption(label="Mobile Development", value="mobile_dev", description="Flutter, Android, Kotlin", emoji="📱"),
            discord.SelectOption(label="Cloud Computing", value="cloud", description="Google Cloud Platform (GCP)", emoji="☁️"),
        ]
        
        super().__init__(
            placeholder="Select your Tech Stacks / 技術分野を選択...",
            min_values=0,
            max_values=len(options),  # Allows selecting multiple items at once
            options=options,
            custom_id="select_tech_roles" # Crucial for persistence
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        guild = interaction.guild
        member = interaction.user
        
        # Track what roles should be added vs removed
        selected_values = self.values
        roles_to_add = []
        roles_to_remove = []

        for key, role_id in self.role_mapping.items():
            role = guild.get_role(role_id)
            if not role:
                continue
                
            if key in selected_values:
                if role not in member.roles:
                    roles_to_add.append(role)
            else:
                if role in member.roles:
                    roles_to_remove.append(role)

        # Bulk apply role adjustments
        if roles_to_add:
            await member.add_roles(*roles_to_add)
        if roles_to_remove:
            await member.remove_roles(*roles_to_remove)

        await interaction.followup.send("Your tech roles have been updated! ロールを更新しました！", ephemeral=True)


class InterestRoleSelect(discord.ui.Select):
    """Dropdown menu for Community Interests"""
    def __init__(self, role_mapping: dict):
        self.role_mapping = role_mapping
        
        options = [
            discord.SelectOption(label="UI / UX Design", value="ui_ux", description="Figma, Product Design, Prototyping", emoji="🎨"),
            discord.SelectOption(label="Competitive Programming", value="comp_prog", description="LeetCode, Algorithms, Math", emoji="💻"),
            discord.SelectOption(label="Hackathons & Events", value="hackathons", description="Building team projects, competitions", emoji="🏆"),
        ]
        
        super().__init__(
            placeholder="Select Community Interests / 興味のある活動...",
            min_values=0,
            max_values=len(options),
            options=options,
            custom_id="select_interest_roles"
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        guild = interaction.guild
        member = interaction.user
        
        selected_values = self.values
        roles_to_add = []
        roles_to_remove = []

        for key, role_id in self.role_mapping.items():
            role = guild.get_role(role_id)
            if not role:
                continue
                
            if key in selected_values:
                if role not in member.roles:
                    roles_to_add.append(role)
            else:
                if role in member.roles:
                    roles_to_remove.append(role)

        if roles_to_add:
            await member.add_roles(*roles_to_add)
        if roles_to_remove:
            await member.remove_roles(*roles_to_remove)

        await interaction.followup.send("Your interest roles have been updated! 興味・関心を更新しました！", ephemeral=True)

# Update your parent view container to include the new dropdown item row
class RoleAssignmentView(discord.ui.View):
    """Container holding all three dropdown menus together"""
    def __init__(self, uni_mapping: dict, tech_mapping: dict, interest_mapping: dict):
        super().__init__(timeout=None)
        self.add_item(UniRoleSelect(uni_mapping))
        self.add_item(TechRoleSelect(tech_mapping))
        self.add_item(InterestRoleSelect(interest_mapping))


# Update your master Cog to include the university tracking system variables
class RoleAssignmentCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        
        self.UNI_ROLES = {
            "meidai": 1516735651272458270,
            "meikoudai": 1516735711234232380,
            "nanzan": 1516735898388136027,
            "meijo": 1516735950913273928,
            "chukyo": 1516736011009265787,
            "other_nagoya": 1516736068723150968,
            "outside_nagoya": 1516736111425228800
        }
        self.TECH_ROLES = {
            "ai_ml": 1516736291201482874,
            "web_dev": 1516736327146541177,
            "mobile_dev": 1516736357861429268,
            "cloud": 1516736399263666256
        }
        self.INTEREST_ROLES = {
            "ui_ux": 1516736682550886524,
            "comp_prog": 1516736789602369556,
            "hackathons": 1516736824213766236
        }

    @commands.Cog.listener()
    async def on_ready(self):
        # Update the boot loader persistence hook
        self.bot.add_view(RoleAssignmentView(self.UNI_ROLES, self.TECH_ROLES, self.INTEREST_ROLES))
        print("Multi-Dropdown System Ready!")

    @commands.command(name="setup_roles")
    async def setup_roles(self, ctx):
        embed = discord.Embed(
            title="Setup Your Profile / プロフィール設定 🚀",
            description=(
                "Customize your profile tags by selecting your university affiliation, "
                "tech stacks, and community interests below. This unlocks relevant channels!\n\n"
                "所属大学、興味のある技術分野、活動内容を選択してください。対応するチャンネルが解放されます！"
            ),
            color=discord.Color.red() # Cycles branding color neatly
        )
        
        view = RoleAssignmentView(self.UNI_ROLES, self.TECH_ROLES, self.INTEREST_ROLES)
        await ctx.send(embed=embed, view=view)

async def setup(bot):
    await bot.add_cog(RoleAssignmentCog(bot))