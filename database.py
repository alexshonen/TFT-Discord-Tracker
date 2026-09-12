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
                    return json.load(f)
            except Exception as e:
                print(f"Erreur lors du chargement des données: {e}")
                return {"players": {}, "channels": {}}
        return {"players": {}, "channels": {}}
    
    def save_data(self):
        """Sauvegarde les données dans le fichier JSON"""
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erreur lors de la sauvegarde: {e}")
    
    def add_player(self, discord_user_id: str, summoner_name: str, puuid: str, summoner_id: str = "",
                   last_tier: str = None, last_rank: str = None, last_lp: int = None):
        """Ajoute un joueur à suivre"""
        self.data["players"][discord_user_id] = {
            "summoner_name": summoner_name,
            "puuid": puuid,
            "summoner_id": summoner_id,
            "last_match_id": None,
            "last_tier": last_tier,
            "last_rank": last_rank,
            "last_lp": last_lp
        }
        self.save_data()
    
    def update_player_rank(self, discord_user_id: str, tier: str, rank: str, lp: int):
        """Met à jour le rang et les LP d'un joueur"""
        if discord_user_id in self.data["players"]:
            self.data["players"][discord_user_id]["last_tier"] = tier
            self.data["players"][discord_user_id]["last_rank"] = rank
            self.data["players"][discord_user_id]["last_lp"] = lp
            self.save_data()
    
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