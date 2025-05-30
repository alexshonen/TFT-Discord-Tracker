"""
Configuration du bot TFT
"""

# Configuration API Riot
RIOT_CONFIG = {
    'region': 'euw1',  # Changez selon votre région (na1, euw1, kr, etc.)
    'continental_region': 'europe',  # europe, americas, asia
    'rate_limit_delay': 1.2,  # Délai entre les appels API (secondes)
    'max_retries': 3,  # Nombre de tentatives en cas d'échec
}

# Configuration Discord
DISCORD_CONFIG = {
    'command_prefix': '!tft ',
    'embed_color': 0x00ff00,
    'max_embed_fields': 25,
}

# Configuration de surveillance
MONITORING_CONFIG = {
    'check_interval': 5,  # Minutes entre chaque vérification
    'match_history_count': 1,  # Nombre de matchs récents à vérifier
    'stats_history_count': 20,  # Nombre de matchs pour les statistiques
    'max_players_per_guild': 50,  # Limite de joueurs par serveur Discord
}

# Messages et textes
MESSAGES = {
    'errors': {
        'player_not_found': "❌ Joueur **{name}** introuvable. Vérifiez l'orthographe.",
        'already_tracking': "❌ Vous suivez déjà un compte: **{name}**",
        'not_tracking': "❌ Vous ne suivez aucun joueur.",
        'no_matches': "❌ Impossible de récupérer l'historique des matchs.",
        'api_error': "❌ Erreur lors de la communication avec l'API Riot Games.",
        'rate_limit': "⏳ Trop de requêtes, veuillez patienter un moment.",
    },
    'success': {
        'player_added': "✅ **{name}** ajouté à votre suivi!",
        'player_removed': "✅ **{name}** retiré de votre suivi.",
        'channel_set': "✅ Canal de notifications défini sur {channel}",
    },
    'info': {
        'searching': "🔍 Recherche du joueur **{name}**...",
        'analyzing': "📊 Analyse des statistiques de **{name}**...",
        'fetching_rank': "🔍 Récupération du rang de **{name}**...",
    }
}

# Emojis et symboles
EMOJIS = {
    'placements': {
        1: "🥇",
        2: "🥈", 
        3: "🥉",
        4: "✅",
        'default': "❌"
    },
    'ranks': {
        'IRON': "🔧",
        'BRONZE': "🥉",
        'SILVER': "🥈",
        'GOLD': "🥇",
        'PLATINUM': "💎",
        'EMERALD': "💚",
        'DIAMOND': "💠",
        'MASTER': "👑",
        'GRANDMASTER': "🏆",
        'CHALLENGER': "⭐"
    },
    'stats': "📊",
    'rank': "🏆",
    'damage': "⚔️",
    'level': "📈",
    'gold': "💰",
    'units': "🔥",
    'traits': "🎯",
    'loading': "⏳",
    'error': "❌",
    'success': "✅",
    'search': "🔍",
}

# Couleurs pour les embeds Discord
COLORS = {
    'success': 0x00ff00,
    'error': 0xff0000,
    'warning': 0xffff00,
    'info': 0x00ffff,
    'gold': 0xFFD700,
    'placements': {
        1: 0xFFD700,  # Or
        2: 0xC0C0C0,  # Argent
        3: 0xCD7F32,  # Bronze
        4: 0x00FF00,  # Vert
        'default': 0xFF0000  # Rouge
    }
}

# Régions supportées
SUPPORTED_REGIONS = {
    'br1': 'Brésil',
    'eun1': 'Europe Nord & Est',
    'euw1': 'Europe Ouest',
    'jp1': 'Japon',
    'kr': 'Corée',
    'la1': 'Amérique Latine Nord',
    'la2': 'Amérique Latine Sud',
    'na1': 'Amérique du Nord',
    'oc1': 'Océanie',
    'ph2': 'Philippines',
    'ru': 'Russie',
    'sg2': 'Singapour',
    'th2': 'Thaïlande',
    'tr1': 'Turquie',
    'tw2': 'Taïwan',
    'vn2': 'Vietnam'
}

CONTINENTAL_REGIONS = {
    'americas': ['br1', 'la1', 'la2', 'na1', 'oc1'],
    'asia': ['jp1', 'kr', 'ph2', 'sg2', 'th2', 'tw2', 'vn2'],
    'europe': ['eun1', 'euw1', 'ru', 'tr1']
}

def get_continental_region(region: str) -> str:
    """Retourne la région continentale pour une région donnée"""
    for continental, regions in CONTINENTAL_REGIONS.items():
        if region in regions:
            return continental
    return 'europe'  # Par défaut

def get_placement_color(placement: int) -> int:
    """Retourne la couleur appropriée pour un placement"""
    if placement == 1:
        return COLORS['placements'][1]
    elif placement <= 4:
        return COLORS['placements'].get(placement, COLORS['placements'][4])
    else:
        return COLORS['placements']['default']

def get_placement_emoji(placement: int) -> str:
    """Retourne l'emoji approprié pour un placement"""
    if placement <= 4:
        return EMOJIS['placements'].get(placement, EMOJIS['placements'][4])
    else:
        return EMOJIS['placements']['default']