#!/bin/bash

# 🛑 Script d'arrêt rapide pour Weaviate Assistant
# Usage: ./stop.sh

set -e

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🛑 Arrêt de Weaviate Assistant${NC}"
echo

# Arrêter tous les services
./run_all.sh stop

echo
echo -e "${GREEN}✅ Tous les services ont été arrêtés${NC}"
echo
