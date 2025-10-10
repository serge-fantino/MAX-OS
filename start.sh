#!/bin/bash

# 🚀 Script de démarrage rapide pour Weaviate Assistant
# Usage: ./start.sh

set -e

# Configuration
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Couleurs
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}🚀 Démarrage de Weaviate Assistant${NC}"
echo

# Vérifier si c'est la première fois
if [ ! -d "venv" ] || [ ! -d "frontend/node_modules" ] || [ ! -d "mcp_server/venv" ]; then
    echo -e "${YELLOW}⚠️  Configuration initiale détectée${NC}"
    echo -e "${YELLOW}Exécution de la configuration...${NC}"
    ./setup.sh
    echo
fi

# Démarrer tous les services
echo -e "${GREEN}Démarrage des services...${NC}"
./run_all.sh start

echo
echo -e "${GREEN}🎉 Weaviate Assistant est prêt !${NC}"
echo
echo -e "${BLUE}Accédez à l'interface sur:${NC} ${GREEN}http://localhost:3000${NC}"
echo
echo -e "${BLUE}Commandes utiles:${NC}"
echo -e "  ${YELLOW}./run_all.sh status${NC}    # Voir le statut"
echo -e "  ${YELLOW}./run_all.sh logs${NC}      # Voir les logs"
echo -e "  ${YELLOW}./run_all.sh stop${NC}      # Arrêter les services"
echo
