from dotenv import load_dotenv
import discord
from discord.ext import commands
import json
from datetime import datetime
from structures import HistoriqueCommandes, ArbreDiscussion
import os

# Configuration du bot
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# Structures de données globales
historique = HistoriqueCommandes()
arbre_discussion = ArbreDiscussion()

# Fichier de sauvegarde
FICHIER_SAUVEGARDE = 'bot_data.json'

# SYSTÈME DE SAUVEGARDE
def sauvegarder_donnees():
    data = {
        'historique': historique.to_dict(),
        'sessions_actives': {
            str(user_id): 'active' 
            for user_id in arbre_discussion.sessions_utilisateurs.keys()
        },
        'timestamp': datetime.now().isoformat()
    }
    
    try:
        with open(FICHIER_SAUVEGARDE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f" Données sauvegardées avec succès ({FICHIER_SAUVEGARDE})")
    except Exception as e:
        print(f" Erreur lors de la sauvegarde : {e}")

def charger_donnees():
    """Charge les données depuis le fichier JSON"""
    if not os.path.exists(FICHIER_SAUVEGARDE):
        print(" Aucun fichier de sauvegarde trouvé. Démarrage avec des données vierges.")
        return
    
    try:
        with open(FICHIER_SAUVEGARDE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Charger l'historique
        if 'historique' in data:
            historique.from_dict(data['historique'])
            print(f" Historique chargé : {historique.size} commandes")
        
        print(f" Données chargées depuis {FICHIER_SAUVEGARDE}")
    except Exception as e:
        print(f" Erreur lors du chargement : {e}")


#  ÉVÉNEMENTS DU BOT 
@bot.event
async def on_ready():
    """Événement déclenché quand le bot est prêt"""
    print(f' Bot connecté en tant que {bot.user}')
    charger_donnees()
# ÉVÉNEMENT DE MESSAGE
@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    contenu = message.content

    if contenu.strip().lstrip('-').isdigit():
        nombre = int(contenu.strip())
        await message.channel.send(str(nombre + 1))
        return
# Enregistrement des commandes dans l'historique
    if contenu.startswith('!'):
        # Ne pas enregistrer la commande !derniere dans l'historique
        commande_prefixe = contenu.split()[0].lower()
        if commande_prefixe != '!derniere':
            historique.ajouter_commande(
                message.author.id,
                contenu,
                datetime.now().isoformat()
            )
            sauvegarder_donnees()

    if "quoi" in contenu.lower().strip():
        await message.channel.send("feur")
        return

    if arbre_discussion.get_session_active(message.author.id) and not contenu.startswith('!'):
        question, reponse = arbre_discussion.traiter_reponse(
            message.author.id,
            contenu
        )
        if reponse:
            await message.channel.send(reponse)
        if question:
            await message.channel.send(question)
        sauvegarder_donnees()
        return

    await bot.process_commands(message)

import random

@bot.command(name="pfc")
async def pierre_feuille_ciseaux(ctx, choix_utilisateur: str):

    choix_utilisateur = choix_utilisateur.lower()
    options = ["pierre", "feuille", "ciseaux"]
    
    if choix_utilisateur not in options:
        await ctx.send(" Choix invalide ! Utilise : pierre, feuille ou ciseaux")
        return

    # Choix du bot
    choix_bot = random.choice(options)

    # Déterminer le résultat
    if choix_utilisateur == choix_bot:
        resultat = "Again ! "
    elif (choix_utilisateur == "pierre" and choix_bot == "ciseaux") or \
         (choix_utilisateur == "feuille" and choix_bot == "pierre") or \
         (choix_utilisateur == "ciseaux" and choix_bot == "feuille"):
        resultat = "bj^^"
    else:
        resultat = "eznoob  "

    # Réponse
    embed = discord.Embed(title="Pierre-Feuille-Ciseaux", color=discord.Color.green())
    embed.add_field(name="Ton choix", value=choix_utilisateur, inline=True)
    embed.add_field(name="Mon choix", value=choix_bot, inline=True)
    embed.add_field(name="Résultat", value=resultat, inline=False)

    await ctx.send(embed=embed)



#  COMMANDES - HISTORIQUE 
@bot.command(name='derniere')
async def derniere_commande(ctx):
    """Affiche la dernière commande exécutée"""
    derniere = historique.get_derniere_commande()
    
    if derniere is None:
        await ctx.send(" Aucune commande dans l'historique.")
        return
    
    user = await bot.fetch_user(derniere['user_id'])
    embed = discord.Embed(
        title=" Dernière commande",
        color=discord.Color.blue()
    )
    embed.add_field(name="Utilisateur", value=user.name, inline=False)
    embed.add_field(name="Commande", value=derniere['command'], inline=False)
    embed.add_field(name="Date", value=derniere['timestamp'], inline=False)
    
    await ctx.send(embed=embed)

@bot.command(name='mescommandes')
async def mes_commandes(ctx):
    """Affiche toutes les commandes de l'utilisateur"""
    commandes = historique.get_commandes_utilisateur(ctx.author.id)
    
    if not commandes:
        await ctx.send(" Aucune commande trouvée pour ton compte.")
        return
    
    embed = discord.Embed(
        title=f" Historique de {ctx.author.name}",
        color=discord.Color.green()
    )
    
    # Limiter à 10 dernières commandes pour ne pas surcharger
    for i, cmd in enumerate(commandes[:10], 1):
        embed.add_field(
            name=f"{i}. {cmd['command'][:50]}",
            value=f" {cmd['timestamp']}",
            inline=False
        )
    
    if len(commandes) > 10:
        embed.set_footer(text=f"... et {len(commandes) - 10} commande(s) de plus")
    
    await ctx.send(embed=embed)

@bot.command(name='viderhistorique')
async def vider_historique(ctx):
    """Vide tout l'historique (admin uniquement pour tout, sinon personnel)"""
    # Vérifier si l'utilisateur est admin
    if ctx.author.guild_permissions.administrator:
        historique.vider_historique()
        sauvegarder_donnees()
        await ctx.send(" Historique complet vidé !")
    else:
        historique.vider_historique_utilisateur(ctx.author.id)
        sauvegarder_donnees()
        await ctx.send(" Ton historique personnel a été vidé !")


#  COMMANDES - ARBRE DE DISCUSSION 
@bot.command(name='conversation')
async def aide(ctx):
    """Lance la conversation guidée"""
    question = arbre_discussion.demarrer_session(ctx.author.id)
    
    embed = discord.Embed(
        title=" Assistant d'orientation",
        description=question,
        color=discord.Color.purple()
    )
    embed.set_footer(text="Réponds directement sans préfixe ! | !reset pour recommencer")
    
    await ctx.send(embed=embed)
    sauvegarder_donnees()

@bot.command(name='reset')
async def reset_discussion(ctx):
    """Recommence la discussion depuis le début"""
    question = arbre_discussion.reset_session(ctx.author.id)
    
    embed = discord.Embed(
        title=" Discussion réinitialisée",
        description=question,
        color=discord.Color.orange()
    )
    
    await ctx.send(embed=embed)
    sauvegarder_donnees()

@bot.command(name='speakabout')
async def speak_about(ctx, *, sujet: str):
    """Vérifie si un sujet existe dans l'arbre de discussion"""
    existe = arbre_discussion.chercher_sujet(sujet)
    
    if existe:
        await ctx.send(f" Oui, je peux parler de **{sujet}** ! Utilise !conversation pour commencer.")
    else:
        await ctx.send(f" Non, je ne peux pas parler de **{sujet}**.")


#  COMMANDES - UTILITAIRES 
@bot.command(name='commandes')
async def liste_commandes(ctx):
    """Affiche toutes les commandes disponibles"""
    embed = discord.Embed(
        title=" Liste des commandes",
        description="Voici toutes les commandes disponibles :",
        color=discord.Color.gold()
    )
    
    embed.add_field(
        name=" Historique",
        value=(
            "`!derniere` - Dernière commande exécutée\n"
            "`!mescommandes` - Ton historique complet\n"
            "`!viderhistorique` - Vider ton historique"
        ),
        inline=False
    )
    
    embed.add_field(
        name=" Discussion",
        value=(
            "`!conversation` - Lancer l'assistant d'orientation\n"
            "`!reset` - Recommencer la discussion\n"
            "`!speakabout <sujet>` - Vérifier si un sujet existe"
        ),
        inline=False
    )
    
    embed.add_field(
        name=" Utilitaires",
        value=(
            "`!commandes` - Afficher cette liste\n"
            "`!ping` - Vérifier la latence\n"
            "`!save` - Sauvegarder manuellement (admin)"
        ),
        inline=False
    )
    
    await ctx.send(embed=embed)

@bot.command(name='ping')
async def ping(ctx):
    """Affiche la latence du bot"""
    latence = round(bot.latency * 1000)
    await ctx.send(f" Pong ! Latence : {latence}ms")

@bot.command(name='save')
@commands.has_permissions(administrator=True)
async def save_manual(ctx):
    """Sauvegarde manuelle des données (admin uniquement)"""
    sauvegarder_donnees()
    await ctx.send(" Données sauvegardées manuellement !")


#  GESTION DES ERREURS 
@bot.event
async def on_command_error(ctx, error):
    """Gestion des erreurs"""
    if isinstance(error, commands.CommandNotFound):
        await ctx.send(" Commande inconnue. Utilise `!commandes` pour voir la liste.")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send(" Tu n'as pas la permission d'utiliser cette commande.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f" Argument manquant. Utilise `!commandes` pour voir la syntaxe.")
    else:
        await ctx.send(f" Une erreur est survenue : {str(error)}")
        print(f"Erreur : {error}")


#  DÉMARRAGE DU BOT 
if __name__ == "__main__":
    print(" Démarrage du bot...")
    print("-" * 60)

    load_dotenv()
    TOKEN = os.getenv("DISCORD_TOKEN")
 
    print("-" * 60)
     
    try:
        bot.run(TOKEN)
    except KeyboardInterrupt:
        print("\n Arrêt du bot...")
        sauvegarder_donnees()
    except discord.errors.LoginFailure:
        print("\n ERREUR : Token invalide !")
        print("Vérifie que tu as bien copié le token complet depuis le portail développeur.")
        sauvegarder_donnees()
    except Exception as e:
        print(f" Erreur fatale : {e}")
        sauvegarder_donnees()


 # ARRÊT DU BOT 
@bot.event
async def on_disconnect():
    """Sauvegarde avant déconnexion"""
    print(" Déconnexion détectée, sauvegarde des données...")
    sauvegarder_donnees()