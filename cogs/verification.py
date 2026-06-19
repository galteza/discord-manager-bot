import discord
from discord.ext import commands
import yaml
import traceback

from pathlib import Path


"""
This cog is for greeting the user in the assigned channel and asking it for their affiliation.
1. Open entry to the discord, the user is assigned the role of "Unverified"
2. They are in a channel with a message displaying a button to apply for access.
3. A modal pops up when and requests the user to answer the question.
4. Answers will be sent to the admin/leaders channel for verification. Check for accept, x for deny.
5. When accept, remove "Unverified" role and give "Unintroduced" role. Provide access to the introduction channel.
    When deny, open a reply modal to ask the leaders to give a short explanation.
6. Notification of result is sent to the DM of the user.
"""

class DenialReasonModal(discord.ui.Modal, title="Reason for Denial / 却下の理由"):
    """This is the modal that pops up ONLY for the leader when they click Deny."""

    reason = discord.ui.TextInput(
        label="Explanation for Applicant / 申請者への説明",
        style=discord.TextStyle.paragraph,
        placeholder="e.g., Please provide your full name instead of an alias. / 本名を入力してください。",
        required=True,
        max_length=500
    )

    def __init__(self, applicant: discord.Member, review_message: discord.Message):
        super().__init__()
        self.applicant = applicant
        self.review_message = review_message

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        
        # 1. DM the applicant with the leader's reason
        try:
            dm_embed = discord.Embed(
                title="GDGOC NagoyaU Application Update",
                description=f"Hello {self.applicant.mention},\n\nYour application was not approved for the following reason:\n**{self.reason.value}**\n\nPlease re-apply in the verification channel once fixed!",
                color=discord.Color.red()
            )
            await self.applicant.send(embed=dm_embed)
        except discord.Forbidden:
            pass  # User has DMs closed
            
        # 2. Clean up the review queue panel so other mods know it's handled
        updated_embed = self.review_message.embeds[0]
        updated_embed.color = discord.Color.red()
        updated_embed.title = f"❌ Application Denied by {interaction.user.display_name}"
        updated_embed.add_field(name="Reason Given", value=self.reason.value, inline=False)
        
        await self.review_message.edit(embed=updated_embed, view=None)
        await interaction.followup.send("Application denied and user notified successfully.", ephemeral=True)


class AdminReviewView(discord.ui.View):
    """The interactive buttons attached to the application log in the admin channel."""
    def __init__(self, applicant: discord.Member, role_unverified_id: int, role_unintroduced_id: int):
        super().__init__(timeout=None)
        self.applicant = applicant
        self.unverified_id = role_unverified_id
        self.unintroduced_id = role_unintroduced_id

    @discord.ui.button(label="Accept / 承認", style=discord.ButtonStyle.green, custom_id="verify_accept")
    async def accept_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        
        guild = interaction.guild
        unverified_role = guild.get_role(self.unverified_id)
        unintroduced_role = guild.get_role(self.unintroduced_id)
        
        # Shift roles on the target applicant
        if unverified_role in self.applicant.roles:
            await self.applicant.remove_roles(unverified_role)
        # if unintroduced_role not in self.applicant.roles:
        #     await self.applicant.add_roles(unintroduced_role)

        # Update the admin review panel layout to show it's completed
        embed = interaction.message.embeds[0]
        embed.color = discord.Color.green()
        embed.title = f"🟢 Application Approved by {interaction.user.display_name}"
        
        await interaction.message.edit(embed=embed, view=None)
        
        # Send a quick confirmation to the chat
        await interaction.followup.send(f"Approved {self.applicant.mention}!", ephemeral=True)

        try:
            dm_embed = discord.Embed(
                title="Welcome to GDGOC NagoyaU! ようこそ！",
                description=f"Hello {self.applicant.mention},\n\nYour application was approved! Please make sure to head to the #introductions channel and post a quick intro about yourself. We look forward to seeing you around the server!\n\n申請が承認されました！#introductions チャンネルで自己紹介を投稿してください。サーバー内でお会いできるのを楽しみにしています！",
                color=discord.Color.green()
            )
            await self.applicant.send(embed=dm_embed)
        except discord.Forbidden:
            pass  # User has DMs closed

    @discord.ui.button(label="Deny / 却下", style=discord.ButtonStyle.red, custom_id="verify_deny")
    async def deny_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(DenialReasonModal(self.applicant, interaction.message))


class VerificationModal(discord.ui.Modal):
    """The primary onboarding application form parsed directly from the YAML."""
    def __init__(self, cog):
        # Read parameters out of your clean YAML spec
        
        try:

            current_dir = Path(__file__).resolve().parent
            welmodal_path = current_dir.parent / "configs" / "welcome_modal.yaml"

            with open(welmodal_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)

            super().__init__(title=config['data']['title'], custom_id=config['data']['custom_id'])
            self.cog = cog

            self.inputs = {}
            for row in config['data']['components']:
                component_data = row['components'][0]
                field = discord.ui.TextInput(
                    label=component_data['label'],
                    style=discord.TextStyle.short if component_data['style'] == 1 else discord.TextStyle.paragraph,
                    placeholder=component_data['placeholder'],
                    required=component_data['required'],
                    custom_id=component_data['custom_id']
                )
                self.inputs[component_data['custom_id']] = field
                self.add_item(field)

        except Exception as e:
            print(f"🚨 MODAL BUILD FAILED: {e}")
            traceback.print_exc() # Prints the exact line number of the crash
            
            # Fallback so it doesn't just say "Interaction Failed"
            super().__init__(title="Error loading form", custom_id="error_modal")
            self.add_item(discord.ui.TextInput(label="Error", default=str(e)[:100]))

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.send_message("Thank you! Your application has been submitted for review.", ephemeral=True)
        
        # Package data into a pristine Embed log for the core leaders team channel
        admin_channel = interaction.guild.get_channel(self.cog.ADMIN_CHANNEL_ID)
        
        embed = discord.Embed(
            title="📥 New GDGOC Member Application",
            description=f"**Applicant:** {interaction.user.mention} ({interaction.user.name})",
            color=discord.Color.blue()
        )
        embed.set_thumbnail(url=interaction.user.display_avatar.url)
        
        for custom_id, field in self.inputs.items():
            val = field.value if field.value else "Not provided"
            embed.add_field(name=field.label, value=val, inline=False)
            
        # Spawn the review message containing the Accept/Deny control buttons
        view = AdminReviewView(interaction.user, self.cog.ROLE_UNVERIFIED_ID, self.cog.ROLE_UNINTRODUCED_ID)
        await admin_channel.send(embed=embed, view=view)

# class SetupView(discord.ui.View):
#     """The static persistent button sitting in the public gatekeeping channel."""
#     def __init__(self, cog):
#         super().__init__(timeout=None)
#         self.cog = cog

#     @discord.ui.button(label="Apply for Access / 登録申請", style=discord.ButtonStyle.blurple, custom_id="trigger_apply")
#     async def apply_button(self, interaction: discord.Interaction, button: discord.ui.Button):
#         await interaction.response.send_modal(VerificationModal(self.cog))

class SetupView(discord.ui.View):
    """The static persistent button sitting in the public gatekeeping channel."""
    def __init__(self, cog):
        super().__init__(timeout=None)
        self.cog = cog

    # THIS CATCHES SILENT BUTTON CRASHES
    async def on_error(self, interaction: discord.Interaction, error: Exception, item: discord.ui.Item):
        print(f"\n🚨 BUTTON CRASHED 🚨")
        print(f"Item: {item.custom_id}")
        print(f"Error: {error}")
        import traceback
        traceback.print_exc()

    @discord.ui.button(label="Apply for Access / 登録申請", style=discord.ButtonStyle.blurple, custom_id="trigger_apply")
    async def apply_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        print("\n🔘 BUTTON CLICKED! Attempting to build and send Modal...")
        
        # Build the modal
        modal = VerificationModal(self.cog)
        
        print("✅ Modal built in memory. Sending to Discord...")
        # Send it to the user
        await interaction.response.send_modal(modal)
        print("🚀 Modal sent successfully!")

class VerificationCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        
        self.ADMIN_CHANNEL_ID = 1516271158847209615  # Leader review dashboard channel
        self.ROLE_UNVERIFIED_ID = 1516783694382108792
        self.ROLE_UNINTRODUCED_ID = 1516739400518729808
        self.INTRO_CHANNEL_ID = 1489851280510943305 # changed

    @commands.Cog.listener()
    async def on_ready(self):
        # Register the view persistently so button interactions work even after bot restarts
        self.bot.add_view(SetupView(self))
        print("GDGOC Verification Cog Loaded!")

    @commands.command(name="setup_verify")
    @commands.has_permissions(administrator=True)
    async def setup_verify(self, ctx):
        """Run this admin command once in your welcome channel to spawn the entry button block."""
        embed = discord.Embed(
            title="Welcome to GDGOC NagoyaU!",
            description=(
                "Welcome! To gain access to the full server, please click the button below "
                "to submit a quick verification application for our core leadership team to review.\n\n"
                "GDGOD NagoyaU へようこそ！サーバーに参加するには、下のボタンから申請を行ってください。"
            ),
            color=discord.Color.blue() # Or default blue
        )
        await ctx.send(embed=embed, view=SetupView(self))


    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        # 1. Ignore bot messages entirely so it doesn't loop
        if message.author.bot:
            return

        # 2. Check if the message was sent inside the dedicated #introductions channel
        if message.channel.id == self.INTRO_CHANNEL_ID:
            member = message.author
            guild = message.guild
            
            unintroduced_role = guild.get_role(self.ROLE_UNINTRODUCED_ID)
            
            # 3. Target ONLY users who are currently waiting for introduction validation
            if unintroduced_role in member.roles:
                # 🚀 The Upgrade Sequence:
                
                # Fetch your full member role (or let Discord Onboarding handle it from here)
                # If you have a specific @Full Member role, grab it here:
                # full_member_role = guild.get_role(YOUR_FULL_MEMBER_ROLE_ID)
                
                try:
                    # Remove the restricted intro gate role
                    await member.remove_roles(unintroduced_role)
                    
                    # Optional: Add a permanent @Full Member role if your server uses one
                    # await member.add_roles(full_member_role)
                    
                    # 4. Celebrate their entry! React to their introduction
                    await message.add_reaction("🚀")
                    await message.add_reaction("👋")
                    
                    # 5. DM them a clean confirmation onboarding message
                    welcome_embed = discord.Embed(
                        title="🎉 Server Unlocked! / サーバーが解放されました！",
                        description=(
                            f"Thank you for introducing yourself, {member.mention}!\n\n"
                            "You now have full access to the GDGOC Nagoya University server. "
                            "Head over to our role-assignment channels to customize your profile and join tech categories!\n\n"
                            "自己紹介ありがとうございます！サーバーの全チャンネルが解放されました。"
                            "ロール設定チャンネルで興味のある技術を選んでみてください！"
                        ),
                        color=discord.Color.google_green() # Safe fallback standard green
                    )
                    await member.send(embed=welcome_embed)
                    
                except discord.Forbidden:
                    print(f"Error: Bot lacks permissions to manage roles for {member.display_name}")

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        """Triggers instantly the millisecond a user connects to the server."""
        print(f"📥 {member.display_name} has joined the guild. Auto-assigning role...")
        
        guild = member.guild
        unverified_role = guild.get_role(self.ROLE_UNVERIFIED_ID)
        
        if unverified_role:
            try:
                # Instantly assign the role
                await member.add_roles(unverified_role)
                print(f"✅ Successfully assigned Unverified role to {member.display_name}")
            except discord.Forbidden:
                print(f"❌ PERMISSION ERROR: The bot cannot assign roles. Check hierarchy!")
            except discord.HTTPException as e:
                print(f"🚨 Network/API failed during auto-role: {e}")
        else:
            print(f"❌ ERROR: Could not find a role with ID {self.ROLE_UNVERIFIED_ID} in this server.")

async def setup(bot):
    await bot.add_cog(VerificationCog(bot))