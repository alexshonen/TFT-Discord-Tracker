# TFT Tracker

A small discord bot to track your TFT Games.  
My usage of this bot is private so I will not give any invitation link for this bot, but if you want to use this bot or customize it you can use this code.  
For this code you need to create a Discord APP and get a token ID, get yourself a Riot API Key, and a place to run the bot.  

## Configuration
1. Create an '.env' file following the exemple from '.env.example'  
2. Add your Discord Token  
3. Add your Riot API Key  

## Commands

- `!tft add <gameName#tagLine>` : Add a Riot account to follow (format: `Pseudo#TAG`, 1 account per Discord user)  
- `!tft remove` : Remove your account from the tracking list  
- `!tft rank [gameName#tagLine]` : View player's current TFT rank and LP (shows your own if no name given)  
- `!tft stats [gameName#tagLine]` : Detailed player statistics over the last 10 games (Top 4 rate, winrate)  
- `!tft channel` : Set the current Discord channel for automatic game end notifications  
- `!tft list` : List all followed players on this server  
- `!tft help` : Display the list of available commands  

## Notes

• Notifications of ended game are automatic  
• This bot checks new games every 5 minutes  
• The bot of the comments in the code are in french because I'm french :p  
