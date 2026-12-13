import json
import os
from typing import Dict, List, Optional

class SimpleDatabase:
    def __init__(self, filename: str = "players.json"):
        self.filename = filename
        self.data = self.load_data()
    
    def load_data(self) -> Dict:
        """Charge les données depuis le fichier JSON"""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except Exception as e:
                print(f"Erreur lors du chargement des données: {e}")
                data = {"players": {}, "channels": {}}
        else:
            data = {"players": {}, "channels": {}}
        self.migrate_legacy_ranks(data)
        return data

    @staticmethod
    def migrate_legacy_ranks(data: Dict):
        """Convertit l'ancien format (last_tier/last_rank/last_lp) vers le format par queueType"""
        for player in data.get("players", {}).values():
            if "last_ranks" not in player and player.get("last_tier"):
                player["last_ranks"] = {
                    "RANKED_TFT": {
                        "tier": player.get("last_tier"),
                        "rank": player.get("last_rank"),
                        "lp": player.get("last_lp")
                    }
                }
            player.pop("last_tier", None)
            player.pop("last_rank", None)
            player.pop("last_lp", None)
    
    def save_data(self):
        """Sauvegarde les données dans le fichier JSON"""
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erreur lors de la sauvegarde: {e}")
    
    def add_player(self, discord_user_id: str, summoner_name: str, puuid: str, summoner_id: str = "",
                   last_ranks: Dict = None):
        """Ajoute un joueur à suivre. last_ranks: {queueType: {tier, rank, lp}}"""
        self.data["players"][discord_user_id] = {
            "summoner_name": summoner_name,
            "puuid": puuid,
            "summoner_id": summoner_id,
            "last_match_id": None,
            "last_ranks": last_ranks or {}
        }
        self.save_data()
    
    def update_player_rank(self, discord_user_id: str, queue_type: str, tier: str, rank: str, lp: int):
        """Met à jour le rang et les LP d'un joueur pour un queueType donné"""
        if discord_user_id in self.data["players"]:
            ranks = self.data["players"][discord_user_id].setdefault("last_ranks", {})
            ranks[queue_type] = {"tier": tier, "rank": rank, "lp": lp}
            self.save_data()
    
    def get_player_rank(self, discord_user_id: str, queue_type: str) -> Optional[Dict]:
        """Retourne le rang précédent {tier, rank, lp} pour un queueType donné"""
        player = self.data["players"].get(discord_user_id)
        if not player:
            return None
        return player.get("last_ranks", {}).get(queue_type)
    
    def remove_player(self, discord_user_id: str):
        """Supprime un joueur de la liste de suivi"""
        if discord_user_id in self.data["players"]:
            del self.data["players"][discord_user_id]
            self.save_data()
            return True
        return False
    
    def get_all_players(self) -> Dict:
        """Retourne tous les joueurs suivis"""
        return self.data["players"]
    
    def get_player(self, discord_user_id: str) -> Optional[Dict]:
        """Retourne les informations d'un joueur spécifique"""
        return self.data["players"].get(discord_user_id)
    
    def update_last_match(self, discord_user_id: str, match_id: str):
        """Met à jour le dernier match d'un joueur"""
        if discord_user_id in self.data["players"]:
            self.data["players"][discord_user_id]["last_match_id"] = match_id
            self.save_data()
    
    def set_notification_channel(self, guild_id: str, channel_id: str):
        """Définit le canal de notification pour un serveur"""
        self.data["channels"][guild_id] = channel_id
        self.save_data()
    
    def get_notification_channel(self, guild_id: str) -> Optional[str]:
        """Récupère le canal de notification d'un serveur"""
        return self.data["channels"].get(guild_id)