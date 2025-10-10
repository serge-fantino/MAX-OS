#!/bin/bash

# 🛠️ Script de configuration initiale pour Weaviate Assistant
# Usage: ./setup.sh

set -e

# Configuration
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Couleurs pour les logs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Vérifier les prérequis
check_prerequisites() {
    log_info "Vérification des prérequis..."
    
    # Python
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 n'est pas installé"
        exit 1
    fi
    
    local python_version=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    log_success "Python $python_version détecté"
    
    # Node.js
    if ! command -v node &> /dev/null; then
        log_error "Node.js n'est pas installé"
        exit 1
    fi
    
    local node_version=$(node --version)
    log_success "Node.js $node_version détecté"
    
    # npm
    if ! command -v npm &> /dev/null; then
        log_error "npm n'est pas installé"
        exit 1
    fi
    
    local npm_version=$(npm --version)
    log_success "npm $npm_version détecté"
}

# Créer l'environnement virtuel Python
setup_python_env() {
    log_info "Configuration de l'environnement Python..."
    
    cd "$PROJECT_DIR"
    
    if [ ! -d "venv" ]; then
        log_info "Création de l'environnement virtuel Python..."
        python3 -m venv venv
        log_success "Environnement virtuel créé"
    else
        log_warning "Environnement virtuel Python déjà existant"
    fi
    
    log_info "Activation de l'environnement virtuel..."
    source venv/bin/activate
    
    log_info "Installation des dépendances Python..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    log_success "Dépendances Python installées"
}

# Configurer le frontend
setup_frontend() {
    log_info "Configuration du frontend..."
    
    cd "$PROJECT_DIR/frontend"
    
    if [ ! -d "node_modules" ]; then
        log_info "Installation des dépendances frontend..."
        npm install
        log_success "Dépendances frontend installées"
    else
        log_warning "Dépendances frontend déjà installées"
    fi
}

# Configurer le serveur MCP
setup_mcp() {
    log_info "Configuration du serveur MCP..."
    
    cd "$PROJECT_DIR/mcp_server"
    
    if [ ! -d "venv" ]; then
        log_info "Création de l'environnement virtuel MCP..."
        python3 -m venv venv
        log_success "Environnement virtuel MCP créé"
    else
        log_warning "Environnement virtuel MCP déjà existant"
    fi
    
    log_info "Activation de l'environnement virtuel MCP..."
    source venv/bin/activate
    
    log_info "Installation des dépendances MCP..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    log_success "Dépendances MCP installées"
}

# Créer les répertoires nécessaires
create_directories() {
    log_info "Création des répertoires nécessaires..."
    
    mkdir -p "$PROJECT_DIR/logs"
    mkdir -p "$PROJECT_DIR/data"
    
    log_success "Répertoires créés"
}

# Vérifier la configuration
check_config() {
    log_info "Vérification de la configuration..."
    
    if [ ! -f "$PROJECT_DIR/.env" ]; then
        log_warning "Fichier .env non trouvé"
        if [ -f "$PROJECT_DIR/env.template" ]; then
            log_info "Copie du template de configuration..."
            cp "$PROJECT_DIR/env.template" "$PROJECT_DIR/.env"
            log_warning "⚠️  IMPORTANT: Configurez vos clés API dans le fichier .env"
        else
            log_error "Template de configuration non trouvé"
        fi
    else
        log_success "Fichier .env trouvé"
    fi
}

# Afficher les instructions finales
show_final_instructions() {
    echo
    echo -e "${GREEN}🎉 Configuration terminée avec succès !${NC}"
    echo
    echo -e "${BLUE}Prochaines étapes:${NC}"
    echo -e "1. ${YELLOW}Configurez vos clés API${NC} dans le fichier .env"
    echo -e "2. ${YELLOW}Démarrez l'application${NC} avec: ${GREEN}./run_all.sh start${NC}"
    echo -e "3. ${YELLOW}Accédez à l'interface${NC} sur: ${GREEN}http://localhost:5173${NC}"
    echo
    echo -e "${BLUE}Commandes utiles:${NC}"
    echo -e "  ${GREEN}./run_all.sh start${NC}     # Démarrer tous les services"
    echo -e "  ${GREEN}./run_all.sh stop${NC}      # Arrêter tous les services"
    echo -e "  ${GREEN}./run_all.sh status${NC}    # Voir le statut"
    echo -e "  ${GREEN}./run_all.sh logs${NC}      # Voir les logs"
    echo -e "  ${GREEN}./run_all.sh help${NC}      # Aide complète"
    echo
    echo -e "${BLUE}Services:${NC}"
    echo -e "  ${CYAN}Frontend:${NC} http://localhost:5173"
    echo -e "  ${CYAN}Backend API:${NC} http://localhost:8000"
    echo -e "  ${CYAN}Backend Docs:${NC} http://localhost:8000/docs"
    echo
}

# Fonction principale
main() {
    echo -e "${BLUE}🛠️  Configuration de Weaviate Assistant${NC}"
    echo
    
    check_prerequisites
    create_directories
    setup_python_env
    setup_frontend
    setup_mcp
    check_config
    show_final_instructions
}

# Exécuter la fonction principale
main "$@"
