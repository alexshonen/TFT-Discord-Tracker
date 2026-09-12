#!/usr/bin/env python3
"""
Script de lancement du bot TFT avec gestion des erreurs et redémarrages automatiques
"""

import subprocess
import sys
import time
import os
from datetime import datetime

def log_message(message):
    """Ajoute un timestamp aux messages de log"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")

def check_requirements():
    """Vérifie que les requirements sont installés"""
    try:
        import discord
        import aiohttp
        import dotenv
        log_message("✅ Toutes les dépendances sont installées")
        return True
    except ImportError as e:
        log_message(f"❌ Dépendance manquante: {e}")
        log_message("Installez les dépendances avec: pip install -r requirements.txt")
        return False

def check_env_file():
    """Vérifie que le fichier .env existe et contient les clés nécessaires"""
    if not os.path.exists('.env'):
        log_message("❌ Fichier .env manquant")
        return False
    
    from dotenv import load_dotenv
    load_dotenv()
    
    discord_token = os.getenv('DISCORD_TOKEN')
    riot_api_key = os.getenv('RIOT_API_KEY')
    
    if not discord_token:
        log_message("❌ DISCORD_TOKEN manquant dans le fichier .env")
        return False
    
    if not riot_api_key:
        log_message("❌ RIOT_API_KEY manquant dans le fichier .env")
        return False
    
    log_message("✅ Configuration .env valide")
    return True


def run_bot():
    """Lance le bot avec redémarrage automatique"""
    if not check_requirements():
        return False
    
    if not check_env_file():
        return False
    
    restart_count = 0
    max_restarts = 5
    
    while restart_count < max_restarts:
        try:
            log_message(f"🚀 Démarrage du bot TFT (tentative {restart_count + 1})")
            
# Lancer le bot
            result = subprocess.run([sys.executable, "main.py"], 
                                   capture_output=False, 
                                   text=True,
                                   env={**os.environ, 'PYTHONPATH': '.'})
            
            if result.returncode == 0:
                log_message("✅ Bot arrêté normalement")
                break
            else:
                log_message(f"❌ Bot arrêté avec le code d'erreur {result.returncode}")
                restart_count += 1
                
                if restart_count < max_restarts:
                    wait_time = min(30 * restart_count, 300)  # Attendre entre 30s et 5min
                    log_message(f"⏳ Redémarrage dans {wait_time} secondes...")
                    time.sleep(wait_time)
                
        except KeyboardInterrupt:
            log_message("🔴 Arrêt demandé par l'utilisateur")
            break
        except Exception as e:
            log_message(f"❌ Erreur inattendue: {e}")
            restart_count += 1
            
            if restart_count < max_restarts:
                log_message("⏳ Redémarrage dans 60 secondes...")
                time.sleep(60)
    
    if restart_count >= max_restarts:
        log_message(f"❌ Nombre maximum de redémarrages atteint ({max_restarts})")
        return False
    
    return True

if __name__ == "__main__":
    success = run_bot()
    sys.exit(0 if success else 1)