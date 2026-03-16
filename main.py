import discord
from discord.ext import commands
from discord.ui import Button, View, Modal, TextInput


TOKEN = "TON_TOKEN_ICI"
ID_ROLE_STAFF = 123456789012345678  # ID du rôle Staff
ID_CAT_TICKETS = 123456789012345678 # ID  catégorie pour les tickets
ID_CAT_CANDID = 123456789012345678  # ID de la catégorie pour les candidatures

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)


class CandidatureModal(Modal, title="Formulaire de Candidature RP"):
    nom_rp = TextInput(label="Nom RP", placeholder="Ex: Jean Masqué", min_length=3)
    age = TextInput(label="Âge (IRL)", placeholder="Ex: 22", min_length=1, max_length=2)
    motivation = TextInput(label="Tes motivations", style=discord.TextStyle.paragraph, placeholder="Pourquoi toi ?", min_length=20)

    async def on_submit(self, interaction: discord.Interaction):
        guild = interaction.guild
        category = guild.get_channel(ID_CAT_CANDID)
        
        # Création du salon de candidature
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.get_role(ID_ROLE_STAFF): discord.PermissionOverwrite(read_messages=True)
        }
        
        channel = await guild.create_text_channel(f"candid-{interaction.user.name}", category=category, overwrites=overwrites)
        
        embed = discord.Embed(title="Nouvelle Candidature", color=discord.Color.green())
        embed.add_field(name="Joueur", value=interaction.user.mention)
        embed.add_field(name="Nom RP", value=self.nom_rp.value)
        embed.add_field(name="Âge", value=self.age.value)
        embed.add_field(name="Motivations", value=self.motivation.value, inline=False)
        
        await channel.send(embed=embed)
        await channel.send(f"Merci {interaction.user.mention}, ton dossier est entre les mains du staff.")
        await interaction.response.send_message(f"Ta candidature a été créée : {channel.mention}", ephemeral=True)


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
        
        channel = await guild.create_text_channel(f"ticket-{interaction.user.name}", category=category, overwrites=overwrites)
        await interaction.response.send_message(f"Ticket ouvert : {channel.mention}", ephemeral=True)
        await channel.send(f"Bienvenue {interaction.user.mention}, explique-nous ton problème.")

    @discord.ui.button(label="Déposer Candidature 📝", style=discord.ButtonStyle.success, custom_id="candid_btn")
    async def candid_button(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(CandidatureModal())


@bot.event
async def on_ready():
    print(f"Connecté en tant que {bot.user}")
    bot.add_view(PersistentView()) # Garde les boutons actifs après redémarrage

@bot.command()
@commands.has_permissions(administrator=True)
def setup(ctx):
    embed = discord.Embed(
        title="Secrétariat du Serveur",
        description="Cliquez sur le bouton correspondant à votre demande.",
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed, view=PersistentView())

bot.run(TOKEN)