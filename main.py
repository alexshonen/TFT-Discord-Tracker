import discord
from discord.ext import commands, tasks
import asyncio
import os
from dotenv import load_dotenv
from riot_api import RiotAPI
from database import SimpleDatabase
from utils import create_rank_embed, create_match_result_embed, create_leaderboard_embed

# Charger les variables d'environnement
load_dotenv()

# Configuration
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
RIOT_API_KEY = os.getenv('RIOT_API_KEY')

# Initialisation
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix='!tft ', intents=intents)
bot.remove_command('help')  # Add this line to remove the default help command

# Instances globales
riot_api = RiotAPI(RIOT_API_KEY)
db = SimpleDatabase()

# Files d'attente classées TFT : queue_id -> queueType de la ligue correspondante
RANKED_QUEUE_TYPES = {
    1100: 'RANKED_TFT',             # Classé Solo/Duo
    1150: 'RANKED_TFT_PAIRS',       # Ancien Double Up (déprécié)
    1160: 'RANKED_TFT_DOUBLE_UP',   # Classé Double Up
}

@bot.event
async def on_ready():
    print(f'{bot.user} est connecté!')
    # Démarrer la tâche de vérification des matchs
    check_new_matches.start()

@bot.command(name='add')
async def add_player(ctx, summoner_name: str):
    """Ajoute un joueur à suivre"""
    user_id = str(ctx.author.id)
    
    # Vérifier si le joueur existe déjà
    if db.get_player(user_id):
        await ctx.send(f"❌ Vous suivez déjà un compte: **{db.get_player(user_id)['summoner_name']}**")
        return
    
    await ctx.send(f"🔍 Recherche du joueur **{summoner_name}**...")
    
    # Récupérer les informations du summoner
    summoner_data = await riot_api.get_summoner_by_name(summoner_name)
    
    if not summoner_data:
        await ctx.send(f"❌ Joueur **{summoner_name}** introuvable. Vérifiez l'orthographe (format: Pseudo#TAG).")
        return
    
    try:
        puuid = summoner_data['puuid']
        
        # Récupérer le classement actuel pour initialiser le suivi des LP (toutes les ligues classées)
        rank_data = await riot_api.get_summoner_rank(puuid)
        init_ranks = {}
        if rank_data:
            ranked_queue_types = set(RANKED_QUEUE_TYPES.values())
            for entry in rank_data:
                queue_type = entry.get('queueType')
                if queue_type in ranked_queue_types:
                    init_ranks[queue_type] = {
                        'tier': entry.get('tier'),
                        'rank': entry.get('rank'),
                        'lp': entry.get('leaguePoints', 0)
                    }
        
        # Récupérer le dernier match pour ne notifier que les futures parties
        match_ids = await riot_api.get_match_history(puuid, 1)
        last_match_id = match_ids[0] if match_ids else None
        
        # Ajouter le joueur à la base de données
        db.add_player(
            user_id,
            summoner_name,
            puuid,
            summoner_data.get('id', ''),
            last_ranks=init_ranks
        )
        if last_match_id:
            db.update_last_match(user_id, last_match_id)
        
        solo_rank = init_ranks.get('RANKED_TFT')
        rank_msg = f" (Rang : **{solo_rank['tier']} {solo_rank['rank']}** • **{solo_rank['lp']} LP**)" if solo_rank and solo_rank.get('tier') else ""
        await ctx.send(f"✅ **{summoner_name}** ajouté à votre suivi !{rank_msg}")
    except Exception as e:
        print(f"Erreur données summoner: {e}")
        await ctx.send("❌ Erreur lors de l'ajout du joueur.")

@bot.command(name='remove')
async def remove_player(ctx):
    """Supprime le joueur suivi"""
    user_id = str(ctx.author.id)
    
    player = db.get_player(user_id)
    if not player:
        await ctx.send("❌ Vous ne suivez aucun joueur.")
        return
    
    db.remove_player(user_id)
    await ctx.send(f"✅ **{player['summoner_name']}** retiré de votre suivi.")

@bot.command(name='rank')
async def show_rank(ctx, summoner_name: str = None):
    """Affiche le rang d'un joueur"""
    user_id = str(ctx.author.id)
    
    # Si aucun nom fourni, utiliser le joueur suivi
    if not summoner_name:
        player = db.get_player(user_id)
        if not player:
            await ctx.send("❌ Spécifiez un nom ou ajoutez un compte avec `!tft add <nom>`")
            return
        summoner_name = player['summoner_name']
        puuid = player['puuid']
    else:
        # Rechercher le joueur
        summoner_data = await riot_api.get_summoner_by_name(summoner_name)
        if not summoner_data:
            await ctx.send(f"❌ Joueur **{summoner_name}** introuvable.")
            return
        puuid = summoner_data['puuid']
        summoner_name = summoner_data['name']
    
    await ctx.send(f"🔍 Récupération du rang de **{summoner_name}**...")
    
    # Récupérer le rang
    rank_data = await riot_api.get_summoner_rank(puuid)
    rank_info = riot_api.format_rank_info(rank_data)
    
    # Créer et envoyer l'embed
    embed = create_rank_embed(summoner_name, rank_info)
    await ctx.send(embed=embed)

@bot.command(name='stats')
async def show_stats(ctx, summoner_name: str = None):
    """Affiche les statistiques détaillées d'un joueur"""
    user_id = str(ctx.author.id)
    
    # Si aucun nom fourni, utiliser le joueur suivi
    if not summoner_name:
        player = db.get_player(user_id)
        if not player:
            await ctx.send("❌ Spécifiez un nom ou ajoutez un compte avec `!tft add <nom>`")
            return
        summoner_name = player['summoner_name']
        puuid = player['puuid']
    else:
        # Rechercher le joueur
        summoner_data = await riot_api.get_summoner_by_name(summoner_name)
        if not summoner_data:
            await ctx.send(f"❌ Joueur **{summoner_name}** introuvable.")
            return
        puuid = summoner_data['puuid']
        summoner_name = summoner_data['name']
    
    await ctx.send(f"📊 Analyse des statistiques de **{summoner_name}**...")
    
    # Récupérer le rang et l'historique
    rank_data = await riot_api.get_summoner_rank(puuid)
    match_ids = await riot_api.get_match_history(puuid, 20)
    
    if not match_ids:
        await ctx.send("❌ Impossible de récupérer l'historique des matchs.")
        return
    
    # Analyser les derniers matchs
    top_4_count = 0
    top_1_count = 0
    total_matches = min(len(match_ids), 10)  # Analyser les 10 derniers matchs
    
    for match_id in match_ids[:total_matches]:
        match_data = await riot_api.get_match_details(match_id)
        if match_data:
            # Trouver le participant
            for participant in match_data['info']['participants']:
                if participant['puuid'] == puuid:
                    placement = participant['placement']
                    if placement <= 4:
                        top_4_count += 1
                    if placement == 1:
                        top_1_count += 1
                    break
    
    # Créer l'embed des statistiques
    embed = discord.Embed(
        title=f"📊 Statistiques TFT • {summoner_name}",
        color=0x3498DB
    )
    
    # Rang actuel
    rank_info = riot_api.format_rank_info(rank_data)
    embed.add_field(name="🏆 Rang Actuel", value=f"**{rank_info}**", inline=False)
    
    # Statistiques récentes
    top_4_rate = (top_4_count / total_matches) * 100 if total_matches > 0 else 0
    top_1_rate = (top_1_count / total_matches) * 100 if total_matches > 0 else 0
    
    embed.add_field(name="🔥 Taux de Top 4", value=f"**{top_4_count}/{total_matches}** ({top_4_rate:.1f}%)", inline=True)
    embed.add_field(name="🥇 Taux de Victoire", value=f"**{top_1_count}/{total_matches}** ({top_1_rate:.1f}%)", inline=True)
    embed.set_footer(text="TFT Tracker • Statistiques sur les 10 derniers matchs")
    
    await ctx.send(embed=embed)

@bot.command(name='channel')
async def set_channel(ctx):
    """Définit le canal actuel comme canal de notifications"""
    guild_id = str(ctx.guild.id)
    channel_id = str(ctx.channel.id)
    
    db.set_notification_channel(guild_id, channel_id)
    await ctx.send(f"✅ Canal de notifications défini sur {ctx.channel.mention}")

@bot.command(name='list')
async def list_players(ctx):
    """Liste tous les joueurs suivis sur ce serveur"""
    players = db.get_all_players()
    
    if not players:
        await ctx.send("❌ Aucun joueur suivi pour le moment.")
        return
    
    embed = discord.Embed(
        title="👥 Joueurs suivis",
        color=0x00ff00
    )
    
    player_list = []
    for user_id, player_data in players.items():
        try:
            # Récupérer le membre du serveur au lieu de l'utilisateur global
            member = ctx.guild.get_member(int(user_id))
            discord_name = member.display_name if member else "Utilisateur parti"
            summoner_name = player_data['summoner_name']
            player_list.append(f"• **{discord_name}** → {summoner_name}")
        except Exception as e:
            print(f"Erreur lors de la récupération du membre {user_id}: {e}")
            continue
    
    if player_list:
        embed.description = "\n".join(player_list)
    else:
        embed.description = "Aucun joueur trouvé."
    
    await ctx.send(embed=embed)

@tasks.loop(minutes=5)  # Vérifier toutes les 5 minutes
async def check_new_matches():
    """Vérifie les nouveaux matchs pour tous les joueurs suivis"""
    players = db.get_all_players()
    from tft_data import get_total_lp
    
    for user_id, player_data in list(players.items()):
        try:
            puuid = player_data['puuid']
            summoner_name = player_data['summoner_name']
            last_match_id = player_data.get('last_match_id')
            
            # Récupérer les derniers matchs
            match_ids = await riot_api.get_match_history(puuid, 1)
            
            if not match_ids:
                continue
            
            latest_match_id = match_ids[0]
            
            # Si c'est un nouveau match
            if latest_match_id != last_match_id:
                # Récupérer les détails du match
                match_data = await riot_api.get_match_details(latest_match_id)
                
                if match_data:
                    # Trouver le participant
                    participant_data = None
                    for participant in match_data.get('info', {}).get('participants', []):
                        if participant.get('puuid') == puuid:
                            participant_data = participant
                            break
                    
                    if participant_data:
                        queue_id = match_data.get('info', {}).get('queue_id', 1100)
                        queue_type = RANKED_QUEUE_TYPES.get(queue_id)
                        is_ranked = queue_type is not None
                        
                        lp_info = {'is_ranked': is_ranked, 'diff': None}
                        
                        # Récupérer le classement actuel pour le mode de jeu joué
                        rank_data = await riot_api.get_summoner_rank(puuid)
                        ranked_entry = None
                        if rank_data and queue_type:
                            for entry in rank_data:
                                if entry.get('queueType') == queue_type:
                                    ranked_entry = entry
                                    break
                        
                        if ranked_entry:
                            cur_tier = ranked_entry.get('tier', 'Non classé')
                            cur_rank = ranked_entry.get('rank', '')
                            cur_lp = ranked_entry.get('leaguePoints', 0)
                            
                            lp_info['tier'] = cur_tier
                            lp_info['rank'] = cur_rank
                            lp_info['lp'] = cur_lp
                            
                            previous = db.get_player_rank(user_id, queue_type)
                            
                            if is_ranked and previous and previous.get('tier') and previous.get('rank') is not None and previous.get('lp') is not None:
                                old_total = get_total_lp(previous['tier'], previous['rank'], previous['lp'])
                                new_total = get_total_lp(cur_tier, cur_rank, cur_lp)
                                lp_info['diff'] = new_total - old_total
                            
                            # Mettre à jour le rang et les LP du joueur pour ce queueType
                            db.update_player_rank(user_id, queue_type, cur_tier, cur_rank, cur_lp)
                        
                        # Créer l'embed du résultat
                        embed = create_match_result_embed(summoner_name, match_data, participant_data, lp_info)
                        
                        # Envoyer dans tous les canaux de notification
                        channels = db.data.get('channels', {})
                        for guild_id, channel_id in channels.items():
                            try:
                                channel = bot.get_channel(int(channel_id))
                                if channel:
                                    await channel.send(embed=embed)
                            except Exception as e:
                                print(f"Erreur envoi notification: {e}")
                
                # Mettre à jour le dernier match
                db.update_last_match(user_id, latest_match_id)
                
                # Pause pour éviter le rate limiting
                await asyncio.sleep(1)
                
        except Exception as e:
            print(f"Erreur lors de la vérification pour {user_id}: {e}")
            continue

@bot.command(name='help')
async def show_help(ctx):
    """Affiche l'aide du bot"""
    embed = discord.Embed(
        title="🤖 Aide TFT Bot",
        description="Bot pour suivre vos performances TFT",
        color=0x00ff00
    )
    
    commands_list = [
        "`!tft add <nom>` - Ajouter votre compte à suivre",
        "`!tft remove` - Supprimer votre compte du suivi",
        "`!tft rank [nom]` - Voir le rang d'un joueur",
        "`!tft stats [nom]` - Statistiques détaillées",
        "`!tft channel` - Définir le canal de notifications",
        "`!tft list` - Liste des joueurs suivis",
        "`!tft help` - Afficher cette aide"
    ]
    
    embed.add_field(
        name="📋 Commandes disponibles",
        value="\n".join(commands_list),
        inline=False
    )
    
    embed.add_field(
        name="ℹ️ Notes",
        value="• Les notifications de fin de partie sont automatiques\n• Le bot vérifie les nouveaux matchs toutes les 5 minutes\n• Utilisez `[nom]` pour voir les stats d'autres joueurs",
        inline=False
    )
    
    await ctx.send(embed=embed)

# Gestion des erreurs
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("❌ Argument manquant. Utilisez `!tft help` pour voir les commandes.")
    elif isinstance(error, commands.CommandNotFound):
        await ctx.send("❌ Commande inconnue. Utilisez `!tft help` pour voir les commandes disponibles.")
    else:
        print(f"Erreur de commande: {error}")
        await ctx.send("❌ Une erreur est survenue lors de l'exécution de la commande.")

if __name__ == "__main__":
    if not DISCORD_TOKEN or not RIOT_API_KEY:
        print("❌ Erreur: DISCORD_TOKEN et RIOT_API_KEY doivent être définis dans le fichier .env")
    else:
        print("🚀 Démarrage du bot TFT...")
        bot.run(DISCORD_TOKEN)