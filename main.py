import discord
from discord.ext import commands
from discord.ui import Button, View, Modal, TextInput
import os


TOKEN = os.getenv("DISCORD_TOKEN") 
ID_SERVEUR = 1052563564881248337
ID_ROLE_STAFF = 1457568371552817318
ID_SALON_SETUP = 1483214341988810952


ID_CAT_TICKETS = 0  
ID_CAT_CANDID = 0   

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)


class CandidatureModal(Modal, title="Formulaire de Candidature RP"):
    nom_rp = TextInput(label="Nom Prénom RP", placeholder="Ex: Jean Miller", min_length=3)
    age = TextInput(label="Âge (IRL)", placeholder="Ex: 20", min_length=1, max_length=2)
    experience = TextInput(label="Expérience RP", style=discord.TextStyle.paragraph, placeholder="Tes anciens serveurs (ou débutant)...")
    motivation = TextInput(label="Tes motivations", style=discord.TextStyle.paragraph, placeholder="Pourquoi rejoindre notre ville ?", min_length=20)

    async def on_submit(self, interaction: discord.Interaction):
        guild = interaction.guild
        category = guild.get_channel(ID_CAT_CANDID)
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.get_role(ID_ROLE_STAFF): discord.PermissionOverwrite(read_messages=True)
        }
        
        channel = await guild.create_text_channel(f"📝-{interaction.user.name}", category=category, overwrites=overwrites)
        
        embed = discord.Embed(title="📩 NOUVELLE CANDIDATURE", color=discord.Color.green())
        embed.add_field(name="Candidat", value=interaction.user.mention)
        embed.add_field(name="Nom RP", value=self.nom_rp.value)
        embed.add_field(name="Âge", value=self.age.value)
        embed.add_field(name="Expérience", value=self.experience.value, inline=False)
        embed.add_field(name="Motivations", value=self.motivation.value, inline=False)
        
        await channel.send(content=f"<@&{ID_ROLE_STAFF}>", embed=embed) # Notifie le staff
        await interaction.response.send_message(f"Ta candidature a été transmise : {channel.mention}", ephemeral=True)


class PersistentView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Ouvrir un Ticket 🎫", style=discord.ButtonStyle.primary, custom_id="ticket_btn")
    async def ticket_button(self, interaction: discord.Interaction, button: Button):
        guild = interaction.guild
        category = guild.get_channel(ID_CAT_TICKETS)
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.get_role(ID_ROLE_STAFF): discord.PermissionOverwrite(read_messages=True)
        }
        
        channel = await guild.create_text_channel(f"🎫-{interaction.user.name}", category=category, overwrites=overwrites)
        await interaction.response.send_message(f"Ticket créé : {channel.mention}", ephemeral=True)
        
        embed = discord.Embed(title="🛠️ Support GTA RP", description=f"Bonjour {interaction.user.mention},\nUn membre du staff va prendre en charge ta demande. Merci de patienter.", color=discord.Color.blue())
        await channel.send(embed=embed)

    @discord.ui.button(label="Postuler 📝", style=discord.ButtonStyle.success, custom_id="candid_btn")
    async def candid_button(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(CandidatureModal())

@bot.event
async def on_ready():
    print(f"✅ Bot Secrétaire opérationnel sur le serveur ID: {ID_SERVEUR}")
    bot.add_view(PersistentView())

@bot.command()
@commands.has_permissions(administrator=True)
async def setup(ctx):
    if ctx.channel.id != ID_SALON_SETUP:
        return await ctx.send(f"⚠️ Cette commande doit être utilisée dans le salon <#{ID_SALON_SETUP}>", delete_after=5)
    
    embed = discord.Embed(
        title="🏢 Secrétariat Officiel",
        description="Bienvenue sur le service automatisé.\n\n**- Pour un problème en ville :** Cliquez sur 'Ticket'\n**- Pour nous rejoindre :** Cliquez sur 'Postuler'",
        color=discord.Color.gold()
    )
    embed.set_footer(text="Bot de gestion automatique - GTA RP")
    await ctx.send(embed=embed, view=PersistentView())

bot.run(TOKEN)