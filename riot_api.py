import aiohttp
import asyncio
from typing import Dict, List, Optional
import os

class RiotAPI:
    def __init__(self, api_key: str, region: str = "euw1"):
        self.api_key = api_key
        self.region = region
        #self.account_url = "https://europe.api.riotgames.com"
        self.base_url = f"https://{region}.api.riotgames.com"
        # Configuration complète des headers selon la documentation Riot
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:139.0) Gecko/20100101 Firefox/139.0",
            "Accept-Language": "fr,fr-FR;q=0.8,en-US;q=0.5,en;q=0.3",
            "Accept-Charset": "application/x-www-form-urlencoded; charset=UTF-8",
            "Origin": "https://developer.riotgames.com",
            "X-Riot-Token": api_key
        }
        
        # URL pour les données continentales (classement)
        self.continental_url = "https://europe.api.riotgames.com"
    
    async def get_puuid_by_name(self, summoner_name: str) -> Optional[str]:
        """Récupère le PUUID d'un invocateur par son nom au format 'gameName#tagLine'"""
    
        # Vérifier le format et séparer gameName et tagLine
        if '#' not in summoner_name:
            print("Erreur: Le nom doit être au format 'gameName#tagLine'")
            return None
        
        gameName, tagLine = summoner_name.split('#')
        if not gameName or not tagLine:
            print("Erreur: Format invalide. Exemple: ALEXSH0NEN#444")
            return None
        
        url = f"{self.continental_url}/riot/account/v1/accounts/by-riot-id/{gameName}/{tagLine}"
    
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, headers=self.headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get('puuid')
                    else:
                        print(f"Erreur lors de la récupération du summoner puuid: {response.status}")
                        return None
            except Exception as e:
                print(f"Erreur API: {e}")
                return None

    async def get_summoner_by_name(self, summoner_name: str) -> Optional[Dict]:
        """Récupère les informations d'un invocateur par son nom"""
    
        puuid = await self.get_puuid_by_name(summoner_name)
        if not puuid:
            print("Impossible de récupérer le PUUID pour l'invocateur.")
            return None

        url = f"{self.base_url}/tft/summoner/v1/summoners/by-puuid/{puuid}"
    
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, headers=self.headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Ajouter le nom depuis le paramètre summoner_name
                        data['name'] = summoner_name.split('#')[0]  # On garde juste le gameName
                        return data
                    else:
                        print(f"Erreur lors de la récupération du summoner: {response.status}")
                        print(f"URL: {url}")
                        error_text = await response.text()
                        print(f"Réponse: {error_text}")
                        return None
            except Exception as e:
                print(f"Erreur API: {e}")
                return None
    
    async def get_summoner_rank(self, puuid: str) -> Optional[List[Dict]]:
        """Récupère le classement TFT d'un joueur par son PUUID"""
        url = f"{self.base_url}/tft/league/v1/by-puuid/{puuid}"
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, headers=self.headers) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        print(f"Erreur lors de la récupération du rang: {response.status}")
                        return None
            except Exception as e:
                print(f"Erreur API: {e}")
                return None
    
    async def get_match_history(self, puuid: str, count: int = 20) -> Optional[List[str]]:
        """Récupère l'historique des matchs"""
        url = f"{self.continental_url}/tft/match/v1/matches/by-puuid/{puuid}/ids"
        params = {"count": count}
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, headers=self.headers, params=params) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        print(f"Erreur lors de la récupération de l'historique: {response.status}")
                        return None
            except Exception as e:
                print(f"Erreur API: {e}")
                return None
    
    async def get_match_details(self, match_id: str) -> Optional[Dict]:
        """Récupère les détails d'un match"""
        url = f"{self.continental_url}/tft/match/v1/matches/{match_id}"
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, headers=self.headers) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        print(f"Erreur lors de la récupération du match: {response.status}")
                        return None
            except Exception as e:
                print(f"Erreur API: {e}")
                return None
    
    def format_rank_info(self, rank_data: List[Dict]) -> str:
        """Formate les informations de rang pour l'affichage"""
        if not rank_data:
            return "Non classé"
        
        # Préférer le classé Solo/Duo, sinon prendre le premier classement disponible
        rank_info = rank_data[0]
        for entry in rank_data:
            if entry.get('queueType') == 'RANKED_TFT':
                rank_info = entry
                break
        
        tier = rank_info.get('tier', 'Unranked')
        rank = rank_info.get('rank', '')
        lp = rank_info.get('leaguePoints', 0)
        wins = rank_info.get('wins', 0)
        losses = rank_info.get('losses', 0)
        
        if tier == 'Unranked':
            return "Non classé"
        
        return f"{tier} {rank} - {lp} LP (W:{wins} L:{losses})"
    
    def get_placement_emoji(self, placement: int) -> str:
        """Retourne un emoji basé sur le placement"""
        if placement == 1:
            return "🥇"
        elif placement == 2:
            return "🥈"
        elif placement == 3:
            return "🥉"
        elif placement <= 4:
            return "✅"
        else:
            return "❌"