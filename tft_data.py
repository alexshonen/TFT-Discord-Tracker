"""
Module de gestion et de traduction intelligente des données TFT (Synergies & Champions)
Bypasse les identifiants bruts et internes de l'API Riot grâce à CommunityDragon
et à un dictionnaire de secours intégré.
"""

import json
import os
import re
import urllib.request
from typing import Dict, List, Optional, Tuple

CACHE_FILE = os.path.join(os.path.dirname(__file__), "tft_data_cache.json")

# Dictionnaire de secours pour les noms de synergies problématiques ou internes de Riot
# Couvre Set 13 (Into the Arcane), Set 12, Set 11, Set 10, Set 9 et modes dérivés (DA)
FALLBACK_TRAITS = {
    # Set 13 - Into the Arcane (noms internes Riot -> vrais noms officiels en français)
    "TFT13_Cabal": "Rose noire",
    "TFT13_Crime": "Baron de la chimie",
    "TFT13_Hoverboard": "Feu volant",
    "TFT13_Infused": "Dominateur",
    "TFT13_Challenger": "Assaillant",
    "TFT13_Ambusher": "Embuscade",
    "TFT13_Ambassador": "Émissaire",
    "TFT13_HighRoller": "Flambeuse",
    "TFT13_BloodHunter": "Traqueur sanguinaire",
    "TFT13_Titan": "Sentinelle",
    "TFT13_Martialist": "Artilleur",
    "TFT13_Hextech": "Automate",
    "TFT13_Scrap": "Ferrailleur",
    "TFT13_Sorcerer": "Sorcier",
    "TFT13_FormSwapper": "Transformation",
    "TFT13_Academy": "Académie",
    "TFT13_Bruiser": "Bagarreur",
    "TFT13_Experiment": "Expérimentation",
    "TFT13_Family": "Famille",
    "TFT13_Rebel": "Rebelle",
    "TFT13_Sniper": "Sniper",
    "TFT13_Watcher": "Sentinelle",
    "TFT13_Invoker": "Invocateur",
    "TFT13_Quickstriker": "Rôdeur",
    "TFT13_MissMageTrait": "Mage exilée",

    # Mode DA / Set 18
    "DA_18_Adaptor": "Adaptateur",
    "DA_18_ApexPredator": "Prédateur",
    "DA_18_Battlemage": "Monolithe",
    "DA_18_Blackthorn": "Ronce-obscure",
    "DA_18_Blossom": "Fleur spirituelle",
    "DA_18_Brawler": "Bagarreur",
    "DA_18_Caustic": "Caustique",
    "DA_18_Coven": "Assemblée",
    "DA_18_Defender": "Défenseur",
    "DA_18_Eclipse": "Éclipse",
    "DA_18_Elderwood": "Sylvestre",
    "DA_18_Executioner": "Exécuteur",
    "DA_18_Fae": "Fæ",
    "DA_18_Hunter": "Chasseur",
    "DA_18_Inferno": "Infernal",
    "DA_18_Invoker": "Invocateur",
    "DA_18_Lunar": "Lunaire",
    "DA_18_LuxUniqueTrait": "Avatar",
    "DA_18_Rapidfire": "Tir rapide",
    "DA_18_Rival": "Rival",
    "DA_18_Slayer": "Massacreur",
    "DA_18_Solar": "Solaire",
    "DA_18_Spellweaver": "Sorcier",
    "DA_18_Sprykin": "Farfadet",
    "DA_18_Summoner": "Invocateur",
    "DA_18_Vanguard": "Initiateur",
    "DA_18_ZyraUniqueTrait": "Épines vengeresses",
    "DA_AluneUniqueTrait18": "Lueur d'Alune",
    "DA_Emerald18": "Émeraude",
    "DA_FloraFatalis18": "Flore fatale",
    "DA_Juggernaut18": "Colosse",
    "DA_Primal18": "Primitif",
    "DA_Riftbeast18": "Jungle",

    # Set 12 - Magic n' Mayhem
    "TFT12_Faerie": "Fæ",
    "TFT12_Eldritch": "Innommable",
    "TFT12_Portal": "Portail",
    "TFT12_Witchcraft": "Sorcellerie",
    "TFT12_Honeymancy": "Apimancie",
    "TFT12_Frost": "Givre",
    "TFT12_Pyro": "Pyromancien",
    "TFT12_Sugarcraft": "Pâtissier",
    "TFT12_Arcana": "Arcanes",
    "TFT12_Dragon": "Dragon",
    "TFT12_Chrono": "Chronos",
    "TFT12_Preserver": "Préservateur",
    "TFT12_Vanguard": "Initiateur",
    "TFT12_Warrior": "Guerrier",
    "TFT12_Mage": "Mage",
    "TFT12_Scholar": "Érudit",
    "TFT12_Incantor": "Incantateur",
    "TFT12_Bastion": "Bastion",
    "TFT12_Hunter": "Chasseur",
    "TFT12_Shapeshifter": "Métamorphe",
    "TFT12_Blaster": "Pistolero",

    # Set 11 - Inkborn Fables
    "TFT11_Altruist": "Altruiste",
    "TFT11_Arcanist": "Arcaniste",
    "TFT11_Behemoth": "Béhémoth",
    "TFT11_Bruiser": "Bagarreur",
    "TFT11_Dragonlord": "Seigneur dragon",
    "TFT11_Dryad": "Dryade",
    "TFT11_Duelist": "Duelliste",
    "TFT11_Fated": "Destiné",
    "TFT11_Fortune": "Fortune",
    "TFT11_Ghostly": "Spectral",
    "TFT11_Heavenly": "Céleste",
    "TFT11_Inkshadow": "Ombre d'encre",
    "TFT11_Invoker": "Invocateur",
    "TFT11_Lovers": "Amoureux",
    "TFT11_Mythic": "Mythique",
    "TFT11_Porcelain": "Porcelaine",
    "TFT11_Reaper": "Faucheur",
    "TFT11_Sage": "Sage",
    "TFT11_Sniper": "Sniper",
    "TFT11_Storyweaver": "Tisseur d'histoire",
    "TFT11_Titan": "Titan",
    "TFT11_Umbral": "Ombrenoir",
    "TFT11_Warden": "Garde",

    # Set 10 - Remix Rumble
    "TFT10_Funk": "Disco",
    "TFT10_Alternative": "Emo",
    "TFT10_HeavyMetal": "Pentakill",
    "TFT10_Breakout": "Soliste",
    "TFT10_Classical": "Maestro",
    "TFT10_Jazz": "Jazz",
    "TFT10_Country": "Country",
    "TFT10_EDM": "EDM",
    "TFT10_Hyperpop": "Hyperpop",
    "TFT10_KDA": "K/DA",
    "TFT10_TrueDamage": "True Damage",
}

class TFTDataManager:
    """Gère la traduction et l'enrichissement des données TFT"""
    
    def __init__(self):
        self.trait_translations: Dict[str, str] = dict(FALLBACK_TRAITS)
        self.champion_translations: Dict[str, str] = {}
        self.load_cache()
        # Si le cache est vide ou incomplet, tenter un rafraîchissement
        if len(self.trait_translations) <= len(FALLBACK_TRAITS):
            self.refresh_data(silent=True)

    def load_cache(self):
        """Charge le cache local s'il existe"""
        if os.path.exists(CACHE_FILE):
            try:
                with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    cached_traits = data.get("traits", {})
                    cached_champs = data.get("champions", {})
                    self.trait_translations.update(cached_traits)
                    self.champion_translations.update(cached_champs)
            except Exception as e:
                print(f"Erreur chargement cache TFT: {e}")

    def save_cache(self):
        """Sauvegarde les données dans le cache local"""
        try:
            with open(CACHE_FILE, 'w', encoding='utf-8') as f:
                json.dump({
                    "traits": self.trait_translations,
                    "champions": self.champion_translations
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Erreur sauvegarde cache TFT: {e}")

    def refresh_data(self, silent: bool = False):
        """Télécharge les dernières données officielles depuis CommunityDragon"""
        headers = {'User-Agent': 'Mozilla/5.0 (TFT-Discord-Bot)'}
        try:
            # 1. Traits
            traits_url = 'https://raw.communitydragon.org/latest/plugins/rcp-be-lol-game-data/global/fr_fr/v1/tfttraits.json'
            req = urllib.request.Request(traits_url, headers=headers)
            with urllib.request.urlopen(req, timeout=5) as resp:
                traits_data = json.loads(resp.read().decode('utf-8'))
                for t in traits_data:
                    tid = t.get('trait_id')
                    dname = t.get('display_name')
                    if tid and dname:
                        self.trait_translations[tid] = dname
                        # Mappage sans préfixe
                        if '_' in tid:
                            clean_suffix = tid.split('_', 1)[1]
                            self.trait_translations.setdefault(clean_suffix, dname)

            # 2. Champions
            champs_url = 'https://raw.communitydragon.org/latest/cdragon/tft/fr_fr.json'
            req_c = urllib.request.Request(champs_url, headers=headers)
            with urllib.request.urlopen(req_c, timeout=6) as resp_c:
                cdata = json.loads(resp_c.read().decode('utf-8'))
                for s in cdata.get('setData', []):
                    for champ in s.get('champions', []):
                        api_name = champ.get('apiName')
                        c_name = champ.get('name')
                        if api_name and c_name:
                            self.champion_translations[api_name] = c_name
                            if '_' in api_name:
                                clean_c = api_name.split('_', 1)[1]
                                self.champion_translations.setdefault(clean_c, c_name)

            self.save_cache()
            if not silent:
                print(f"✅ Données TFT rafraîchies : {len(self.trait_translations)} synergies, {len(self.champion_translations)} champions.")
        except Exception as e:
            if not silent:
                print(f"⚠️ Impossible de contacter CommunityDragon (utilisation du cache/fallback) : {e}")

    def clean_raw_name(self, raw_name: str) -> str:
        """Nettoie un nom brut si aucune traduction n'est trouvée"""
        name = raw_name
        # Supprimer les préfixes courants (ex: TFT13_, DA_18_, Set12_, TFT_)
        name = re.sub(r'^(TFT\d+_|DA_\d+_|DA_|Set\d+_|TFT_)', '', name)
        # Supprimer les suffixes techniques (ex: _AD, _AP, UniqueTrait)
        name = re.sub(r'(_AD|_AP|UniqueTrait\d*|Trait\d*)$', '', name)
        # Séparer les mots en CamelCase (ex: FloraFatalis -> Flora Fatalis)
        name = re.sub(r'([a-z])([A-Z])', r'\1 \2', name)
        return name.strip()

    def get_trait_name(self, raw_name: str) -> str:
        """Retourne le vrai nom français d'une synergie TFT"""
        if not raw_name:
            return "Inconnue"
        
        # 1. Correspondance directe dans le dictionnaire
        if raw_name in self.trait_translations:
            return self.trait_translations[raw_name]
        
        # 2. Sans préfixe TFT / DA
        if '_' in raw_name:
            suffix = raw_name.split('_', 1)[1]
            if suffix in self.trait_translations:
                return self.trait_translations[suffix]
        
        # 3. Fallback avec nettoyage intelligent
        return self.clean_raw_name(raw_name)

    def get_champion_name(self, character_id: str) -> str:
        """Retourne le vrai nom français d'un champion TFT"""
        if not character_id:
            return "Inconnu"
        
        if character_id in self.champion_translations:
            return self.champion_translations[character_id]
        
        if '_' in character_id:
            suffix = character_id.split('_', 1)[1]
            if suffix in self.champion_translations:
                return self.champion_translations[suffix]
        
        return self.clean_raw_name(character_id)

    @staticmethod
    def get_style_badge(style: int) -> str:
        """Retourne l'emoji du palier de synergie (Prismatique, Or, Argent, Bronze)"""
        if style >= 4:
            return "🟣"  # Prismatique / Palier maximum
        elif style == 3:
            return "🟡"  # Or
        elif style == 2:
            return "⚪"  # Argent
        elif style == 1:
            return "🟤"  # Bronze
        return "⚫"

    @staticmethod
    def calculate_trait_score(t: Dict) -> int:
        """
        Calcule un score de puissance pour trier les synergies comme dans le client TFT :
        1. Synergies Prismatiques (style >= 4)
        2. Synergies Or multi-unités (style == 3, tier_total > 1)
        3. Synergies Argent (style == 2)
        4. Synergies Or uniques (style == 3, tier_total == 1)
        5. Synergies Bronze (style == 1)
        Plus le nombre d'unités est élevé, plus la synergie a d'impact sur la composition.
        """
        style = t.get('style', 0)
        tier_total = t.get('tier_total', 1)
        num_units = t.get('num_units', 0)
        
        if style >= 4:
            base = 100
        elif style == 3 and tier_total > 1:
            base = 80
        elif style == 2:
            base = 60
        elif style == 3 and tier_total <= 1:
            base = 40
        elif style == 1:
            base = 20
        else:
            base = 0
            
        return base + num_units

    def format_sorted_traits(self, traits: List[Dict], max_display: int = 7) -> str:
        """
        Trie les synergies par force décroissante et les formate avec badges et nombres d'unités.
        """
        if not traits:
            return "Aucune synergie active"
        
        # Garder uniquement les synergies actives
        active_traits = [t for t in traits if t.get('tier_current', 0) > 0]
        if not active_traits:
            return "Aucune synergie active"
        
        # Trier par score de force décroissant
        sorted_traits = sorted(
            active_traits,
            key=lambda t: (
                self.calculate_trait_score(t),
                t.get('num_units', 0),
                t.get('tier_current', 0)
            ),
            reverse=True
        )
        
        formatted_list = []
        for t in sorted_traits[:max_display]:
            badge = self.get_style_badge(t.get('style', 0))
            num_units = t.get('num_units', 0)
            clean_name = self.get_trait_name(t.get('name', ''))
            formatted_list.append(f"{badge} **{num_units}** {clean_name}")
        
        return " • ".join(formatted_list)

    def format_top_units(self, units: List[Dict], count: int = 3) -> List[str]:
        """
        Identifie et formate les champions clés de la composition.
        Priorise les unités par nombre d'objets, étoiles et coût.
        """
        if not units:
            return []
        
        # Exclure les invocations neutres / dummies si possible
        valid_units = [u for u in units if 'Dummy' not in u.get('character_id', '') and 'Target' not in u.get('character_id', '')]
        if not valid_units:
            valid_units = units
        
        # Trier par priorité : équipement (carry/tank), puis étoiles, puis rareté
        sorted_units = sorted(
            valid_units,
            key=lambda u: (
                len(u.get('itemNames', [])),  # Les unités full stuff sont les carries/tanks
                u.get('tier', 1),             # 3 étoiles > 2 étoiles > 1 étoile
                u.get('rarity', 0)            # Coût de la carte
            ),
            reverse=True
        )
        
        formatted_units = []
        for u in sorted_units[:count]:
            name = self.get_champion_name(u.get('character_id', ''))
            tier = u.get('tier', 1)
            stars = "⭐" * tier
            num_items = len(u.get('itemNames', []))
            items_indicator = f" ({num_items} 📦)" if num_items > 0 else ""
            formatted_units.append(f"• **{name}** {stars}{items_indicator}")
        
        return formatted_units

TIER_VALUES = {
    'IRON': 0, 'BRONZE': 400, 'SILVER': 800, 'GOLD': 1200,
    'PLATINUM': 1600, 'EMERALD': 2000, 'DIAMOND': 2400,
    'MASTER': 2800, 'GRANDMASTER': 2800, 'CHALLENGER': 2800
}
DIVISION_VALUES = {'IV': 0, 'III': 100, 'II': 200, 'I': 300}

def get_total_lp(tier: str, division: str, lp: int) -> int:
    """Calcule une valeur numérique absolue de LP pour comparer les gains/pertes inter-rangs"""
    base = TIER_VALUES.get(str(tier).upper(), 0) if tier else 0
    div = DIVISION_VALUES.get(str(division).upper(), 0) if (tier and str(tier).upper() not in ['MASTER', 'GRANDMASTER', 'CHALLENGER']) else 0
    return base + div + (lp or 0)

# Instance globale partagée
tft_data = TFTDataManager()
