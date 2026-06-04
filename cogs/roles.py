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
        # Adds rows sequentially in the UI layout
        self.add_item(UniRoleSelect(uni_mapping))
        self.add_item(TechRoleSelect(tech_mapping))       # From previous code block
        self.add_item(InterestRoleSelect(interest_mapping)) # From previous code block


# Update your master Cog to include the university tracking system variables
class RoleAssignmentCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        
        # ⚠️ Replace these with your real Server Role IDs for each university tag!
        self.UNI_ROLES = {
            "meidai": 111122223333444455,
            "meikoudai": 222233334444555566,
            "nanzan": 333344445555666677,
            "meijo": 444455556666777788,
            "chukyo": 544455556666777788,
            "other_nagoya": 555566667777888899,
            "outside_nagoya": 666677778888999900
        }
        self.TECH_ROLES = {
            "ai_ml": 111111111111111111,
            "web_dev": 222222222222222222,
            "mobile_dev": 333333333333333333,
            "cloud": 444444444444444444
        }
        self.INTEREST_ROLES = {
            "ui_ux": 555555555555555555,
            "comp_prog": 666666666666666666,
            "hackathons": 777777777777777777
        }

    @commands.Cog.listener()
    async def on_ready(self):
        # Update the boot loader persistence hook
        self.bot.add_view(RoleAssignmentView(self.UNI_ROLES, self.TECH_ROLES, self.INTEREST_ROLES))
        print("Bilingual Multi-Dropdown System Ready!")

    @commands.command(name="setup_roles")
    @commands.has_permissions(administrator=True)
    async def setup_roles(self, ctx):
        embed = discord.Embed(
            title="Setup Your Profile / プロフィール設定 🚀",
            description=(
                "Customize your profile tags by selecting your university affiliation, "
                "tech stacks, and community interests below. This unlocks relevant channels!\n\n"
                "所属大学、興味のある技術分野、活動内容を選択してください。対応するチャンネルが解放されます！"
            ),
            color=discord.Color.google_red() # Cycles branding color neatly
        )
        
        view = RoleAssignmentView(self.UNI_ROLES, self.TECH_ROLES, self.INTEREST_ROLES)
        await ctx.send(embed=embed, view=view)

async def setup(bot):
    await bot.add_cog(RoleAssignmentCog(bot))