import discord
from typing import Dict, List

def create_rank_embed(summoner_name: str, rank_info: str) -> discord.Embed:
    """Crée un embed Discord pour afficher le rang"""
    embed = discord.Embed(
        title=f"📊 Classement TFT - {summoner_name}",
        description=rank_info,
        color=0x00ff00
    )
    return embed

def create_match_result_embed(summoner_name: str, match_data: Dict, participant_data: Dict) -> discord.Embed:
    """Crée un embed Discord pour afficher le résultat d'un match"""
    placement = participant_data.get('placement', 0)
    
    # Couleur basée sur le placement
    if placement == 1:
        color = 0xFFD700  # Or
    elif placement <= 4:
        color = 0x00FF00  # Vert
    else:
        color = 0xFF0000  # Rouge
    
    # Emoji basé sur le placement
    if placement == 1:
        emoji = "🥇"
    elif placement == 2:
        emoji = "🥈"
    elif placement == 3:
        emoji = "🥉"
    elif placement <= 4:
        emoji = "✅"
    else:
        emoji = "❌"
    
    embed = discord.Embed(
        title=f"{emoji} Résultat de partie - {summoner_name}",
        color=color
    )
    
    # Informations principales
    embed.add_field(
        name="🏆 Placement",
        value=f"{placement}/8",
        inline=True
    )
    
    # Points de dégâts si disponibles
    if 'total_damage_to_players' in participant_data:
        embed.add_field(
            name="⚔️ Dégâts totaux",
            value=str(participant_data['total_damage_to_players']),
            inline=True
        )
    
    # Niveau atteint
    if 'level' in participant_data:
        embed.add_field(
            name="📈 Niveau",
            value=str(participant_data['level']),
            inline=True
        )
    
    # Or restant
    if 'gold_left' in participant_data:
        embed.add_field(
            name="💰 Or restant",
            value=str(participant_data['gold_left']),
            inline=True
        )
    
    # Composition (top 3 unités)
    if 'units' in participant_data:
        units = participant_data['units']
        if units:
            top_units = sorted(units, key=lambda x: x.get('tier', 0), reverse=True)[:3]
            comp_text = []
            for unit in top_units:
                name = unit.get('character_id', 'Unknown').replace('TFT9_', '').replace('TFT10_', '').replace('TFT11_', '')
                tier = unit.get('tier', 1)
                comp_text.append(f"{name} ⭐{tier}")
            
            if comp_text:
                embed.add_field(
                    name="🔥 Top unités",
                    value="\n".join(comp_text),
                    inline=False
                )
    
    # Traits activés
    if 'traits' in participant_data:
        traits = participant_data['traits']
        active_traits = [trait for trait in traits if trait.get('tier_current', 0) > 0]
        if active_traits:
            trait_text = []
            for trait in active_traits[:5]:  # Top 5 traits
                name = trait.get('name', 'Unknown').replace('TFT9_', '').replace('TFT10_', '').replace('TFT11_', '')
                tier = trait.get('tier_current', 0)
                trait_text.append(f"{name} ({tier})")
            
            if trait_text:
                embed.add_field(
                    name="🎯 Traits actifs",
                    value=" • ".join(trait_text),
                    inline=False
                )
    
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