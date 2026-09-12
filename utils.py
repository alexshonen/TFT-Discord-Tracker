import discord
from typing import Dict, List
from tft_data import tft_data

def create_rank_embed(summoner_name: str, rank_info: str) -> discord.Embed:
    """Crée un embed Discord élégant pour afficher le rang d'un joueur"""
    embed = discord.Embed(
        title=f"🏆 Classement TFT • {summoner_name}",
        description=f"**Rang actuel :**\n{rank_info}",
        color=0x3498DB
    )
    embed.set_footer(text="TFT Tracker")
    return embed

def create_match_result_embed(summoner_name: str, match_data: Dict, participant_data: Dict, lp_info: Dict = None) -> discord.Embed:
    """Crée un embed Discord clair, élégant et complet pour afficher le résultat d'un match TFT"""
    placement = participant_data.get('placement', 0)
    info = match_data.get('info', {})
    queue_id = info.get('queue_id', 1100)
    
    queue_names = {
        1100: "Partie Classée (Ranked)",
        1090: "Partie Normale",
        1130: "Hyper Roll",
        1160: "Double Up",
        1200: "Trésor de Choncc"
    }
    mode_name = queue_names.get(queue_id, "TFT")

    # Thème visuel selon le placement
    if placement == 1:
        color = 0xF1C40F  # Or éclatant
        title = f"🥇 VICTOIRE (Top 1) • {summoner_name}"
        desc = f"👑 Victoire éclatante ! **{summoner_name}** s'impose à la **1ère place** !"
    elif placement == 2:
        color = 0x2ECC71  # Vert victoire
        title = f"🥈 TOP 2 • {summoner_name}"
        desc = f"🥈 Superbe performance ! **{summoner_name}** termine sur la 2ème marche du podium !"
    elif placement == 3:
        color = 0x2ECC71
        title = f"🥉 TOP 3 • {summoner_name}"
        desc = f"🥉 Bien joué ! **{summoner_name}** monte sur le podium avec un **Top 3** !"
    elif placement == 4:
        color = 0x2ECC71
        title = f"✨ TOP 4 • {summoner_name}"
        desc = f"🎉 Contrat rempli ! **{summoner_name}** valide son **Top 4** !"
    else:
        color = 0xE74C3C  # Rouge défaite
        title = f"💀 TOP {placement} • {summoner_name}"
        desc = f"💔 Partie difficile... **{summoner_name}** n'a pas réussi à faire le Top 4."

    embed = discord.Embed(
        title=title,
        description=desc,
        color=color
    )

    # 1. Classement & Mode
    placement_str = f"**#{placement}** / 8\n*{mode_name}*"
    embed.add_field(name="🏆 Classement", value=placement_str, inline=True)

    # 2. Points LP & Rang
    if lp_info and lp_info.get('is_ranked', True):
        diff = lp_info.get('diff')
        cur_tier = lp_info.get('tier', 'Non classé')
        cur_rank = lp_info.get('rank', '')
        cur_lp = lp_info.get('lp', 0)
        
        if diff is not None:
            sign = "+" if diff > 0 else ""
            icon = "📈" if diff > 0 else "📉" if diff < 0 else "⚖️"
            lp_value = f"{icon} **{sign}{diff} LP**\n*{cur_tier} {cur_rank} • {cur_lp} LP*"
        elif cur_tier and cur_tier != 'Non classé':
            lp_value = f"🏆 *{cur_tier} {cur_rank} • {cur_lp} LP*"
        else:
            lp_value = "Non classé"
    else:
        lp_value = "🎮 *Mode non classé*"

    embed.add_field(name="💎 Progression LP", value=lp_value, inline=True)

    # 3. Niveau et Économie
    level = participant_data.get('level', 1)
    gold = participant_data.get('gold_left', 0)
    time_elim = participant_data.get('time_eliminated', 0)
    duration_str = f"{int(time_elim // 60)}m {int(time_elim % 60):02d}s" if time_elim > 0 else ""
    extra_stat = f"\n⏱️ *{duration_str}*" if duration_str else ""
    
    embed.add_field(name="📈 Niveau & Éco", value=f"Niveau **{level}**\n💰 **{gold}** PO restantes{extra_stat}", inline=True)

    # 4. Champions Clés
    units = participant_data.get('units', [])
    top_units = tft_data.format_top_units(units, count=3)
    if top_units:
        embed.add_field(
            name="⚔️ Champions Clés (Carries & Tanks)",
            value="\n".join(top_units),
            inline=False
        )

    # 5. Synergies Principales
    traits = participant_data.get('traits', [])
    traits_text = tft_data.format_sorted_traits(traits, max_display=8)
    if traits_text and traits_text != "Aucune synergie active":
        embed.add_field(
            name="🎯 Synergies Principales",
            value=traits_text,
            inline=False
        )

    match_id = match_data.get('metadata', {}).get('match_id', '')
    footer_text = f"TFT Match Tracker • Match {match_id}" if match_id else "TFT Match Tracker"
    embed.set_footer(text=footer_text)
    return embed

def create_leaderboard_embed(players_data: List[Dict]) -> discord.Embed:
    """Crée un embed pour afficher le classement des amis"""
    embed = discord.Embed(
        title="🏆 Classement des amis",
        color=0x00ff00
    )
    
    if not players_data:
        embed.description = "Aucun joueur suivi pour le moment."
        return embed
    
    # Trier par LP (approximatif, car les rangs sont complexes)
    sorted_players = sorted(players_data, key=lambda x: x.get('lp', 0), reverse=True)
    
    leaderboard_text = []
    for i, player in enumerate(sorted_players[:10], 1):
        rank_emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        name = player.get('name', 'Unknown')
        rank = player.get('rank', 'Unranked')
        lp = player.get('lp', 0)
        
        leaderboard_text.append(f"{rank_emoji} **{name}** - {rank} ({lp} LP)")
    
    embed.description = "\n".join(leaderboard_text)
    return embed