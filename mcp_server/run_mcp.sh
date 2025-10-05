#!/bin/bash
# Script wrapper pour le serveur MCP

# Aller dans le répertoire du projet
cd /Users/serge.fantino/KMSF/weaviate

# Activer l'environnement virtuel et lancer le serveur
source mcp_server/venv/bin/activate
python mcp_server/start_server.py
