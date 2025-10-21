#!/bin/bash

# 🚀 Script de gestion complet pour l'application Weaviate
# Usage: ./run_all.sh [start|stop|restart|status|logs]

set -e

# Configuration
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_PORT=8000
FRONTEND_PORT=3000
MCP_SERVER_DIR="$PROJECT_DIR/mcp_server"

# Couleurs pour les logs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Fichiers PID
BACKEND_PID_FILE="$PROJECT_DIR/.backend.pid"
FRONTEND_PID_FILE="$PROJECT_DIR/.frontend.pid"
MCP_PID_FILE="$PROJECT_DIR/.mcp.pid"

# Fonctions utilitaires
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

log_mcp() {
    echo -e "${PURPLE}[MCP]${NC} $1"
}

log_frontend() {
    echo -e "${CYAN}[FRONTEND]${NC} $1"
}

# Vérifier si un port est utilisé
check_port() {
    local port=$1
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        return 0  # Port utilisé
    else
        return 1  # Port libre
    fi
}

# Vérifier si un processus est en cours
check_process() {
    local pid_file=$1
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0  # Processus actif
        else
            rm -f "$pid_file"
            return 1  # Processus arrêté
        fi
    else
        return 1  # Pas de PID file
    fi
}

# Démarrer le backend
start_backend() {
    log_info "Démarrage du backend..."
    
    if check_process "$BACKEND_PID_FILE"; then
        log_warning "Backend déjà en cours d'exécution (PID: $(cat $BACKEND_PID_FILE))"
        return 0
    fi
    
    if check_port $BACKEND_PORT; then
        log_error "Port $BACKEND_PORT déjà utilisé"
        return 1
    fi
    
    cd "$PROJECT_DIR"
    
    # Vérifier l'environnement virtuel
    if [ ! -d "venv" ]; then
        log_error "Environnement virtuel non trouvé. Exécutez d'abord: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
        return 1
    fi
    
    # Utiliser le Python de l'environnement virtuel directement
    local venv_python="$PROJECT_DIR/venv/bin/python"
    if [ ! -f "$venv_python" ]; then
        log_error "Python de l'environnement virtuel non trouvé: $venv_python"
        return 1
    fi
    
    # Démarrer le backend en arrière-plan
    nohup "$venv_python" api_server.py > logs/backend.log 2>&1 &
    local backend_pid=$!
    echo $backend_pid > "$BACKEND_PID_FILE"
    
    # Attendre que le serveur démarre
    log_info "Attente du démarrage du backend..."
    for i in {1..30}; do
        if check_port $BACKEND_PORT; then
            log_success "Backend démarré avec succès (PID: $backend_pid, Port: $BACKEND_PORT)"
            return 0
        fi
        sleep 1
    done
    
    log_error "Timeout: Backend n'a pas démarré dans les temps"
    return 1
}

# Démarrer le frontend
start_frontend() {
    log_info "Démarrage du frontend..."
    
    if check_process "$FRONTEND_PID_FILE"; then
        log_warning "Frontend déjà en cours d'exécution (PID: $(cat $FRONTEND_PID_FILE))"
        return 0
    fi
    
    if check_port $FRONTEND_PORT; then
        log_error "Port $FRONTEND_PORT déjà utilisé"
        return 1
    fi
    
    cd "$PROJECT_DIR/frontend"
    
    # Vérifier node_modules
    if [ ! -d "node_modules" ]; then
        log_info "Installation des dépendances frontend..."
        npm install
    fi
    
    # Démarrer le frontend en arrière-plan
    nohup npm run dev > ../logs/frontend.log 2>&1 &
    local frontend_pid=$!
    echo $frontend_pid > "$FRONTEND_PID_FILE"
    
    # Attendre que le serveur démarre
    log_info "Attente du démarrage du frontend..."
    for i in {1..30}; do
        if check_port $FRONTEND_PORT; then
            log_success "Frontend démarré avec succès (PID: $frontend_pid, Port: $FRONTEND_PORT)"
            return 0
        fi
        sleep 1
    done
    
    log_error "Timeout: Frontend n'a pas démarré dans les temps"
    return 1
}

# Démarrer le serveur MCP
start_mcp() {
    log_info "Configuration du serveur MCP..."
    
    if [ ! -d "$MCP_SERVER_DIR" ]; then
        log_error "Répertoire MCP non trouvé: $MCP_SERVER_DIR"
        return 1
    fi
    
    cd "$MCP_SERVER_DIR"
    
    # Vérifier l'environnement virtuel MCP
    if [ ! -d "venv" ]; then
        log_info "Création de l'environnement virtuel MCP..."
        python -m venv venv
        source venv/bin/activate
        pip install -r requirements.txt
    else
        source venv/bin/activate
    fi
    
    # Tester que le serveur MCP peut démarrer
    log_info "Test du serveur MCP..."
    cd "$PROJECT_DIR"
    if "$MCP_SERVER_DIR/venv/bin/python" test_mcp_server.py; then
        log_success "Serveur MCP configuré et prêt"
        log_info "💡 Le serveur MCP s'active automatiquement quand Claude Desktop se connecte"
        log_info "📋 Configuration Claude Desktop: ~/.config/claude-desktop/config.json"
        return 0
    else
        log_error "Le serveur MCP n'est pas configuré correctement"
        return 1
    fi
}

# Arrêter un processus
stop_process() {
    local service_name=$1
    local pid_file=$2
    local port=$3
    
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if ps -p "$pid" > /dev/null 2>&1; then
            log_info "Arrêt de $service_name (PID: $pid)..."
            
            # Tentative d'arrêt gracieux
            kill -TERM "$pid" 2>/dev/null || true
            
            # Attendre l'arrêt
            for i in {1..10}; do
                if ! ps -p "$pid" > /dev/null 2>&1; then
                    log_success "$service_name arrêté avec succès"
                    rm -f "$pid_file"
                    return 0
                fi
                sleep 1
            done
            
            # Force kill si nécessaire
            log_warning "Arrêt forcé de $service_name..."
            kill -KILL "$pid" 2>/dev/null || true
            sleep 1
            
            if ! ps -p "$pid" > /dev/null 2>&1; then
                log_success "$service_name arrêté (force kill)"
                rm -f "$pid_file"
            else
                log_error "Impossible d'arrêter $service_name"
                return 1
            fi
        else
            log_warning "$service_name n'était pas en cours d'exécution"
            rm -f "$pid_file"
        fi
    else
        log_warning "$service_name n'était pas en cours d'exécution"
    fi
}

# Arrêter tous les services
stop_all() {
    log_info "Arrêt de tous les services..."
    
    stop_process "Backend" "$BACKEND_PID_FILE" $BACKEND_PORT
    stop_process "Frontend" "$FRONTEND_PID_FILE" $FRONTEND_PORT
    # Note: MCP Server n'a pas de processus permanent à arrêter
    
    # Nettoyer les processus orphelins
    log_info "Nettoyage des processus orphelins..."
    pkill -f "python.*api_server" 2>/dev/null || true
    pkill -f "npm run dev" 2>/dev/null || true
    pkill -f "vite" 2>/dev/null || true
    pkill -f "mcp_server" 2>/dev/null || true
    
    log_success "Tous les services ont été arrêtés"
}

# Afficher le statut
show_status() {
    echo -e "${BLUE}=== STATUT DES SERVICES ===${NC}"
    echo
    
    # Backend
    if check_process "$BACKEND_PID_FILE"; then
        local backend_pid=$(cat "$BACKEND_PID_FILE")
        if check_port $BACKEND_PORT; then
            log_success "Backend: ✅ Actif (PID: $backend_pid, Port: $BACKEND_PORT)"
        else
            log_warning "Backend: ⚠️  PID actif mais port non accessible"
        fi
    else
        log_error "Backend: ❌ Arrêté"
    fi
    
    # Frontend
    if check_process "$FRONTEND_PID_FILE"; then
        local frontend_pid=$(cat "$FRONTEND_PID_FILE")
        if check_port $FRONTEND_PORT; then
            log_success "Frontend: ✅ Actif (PID: $frontend_pid, Port: $FRONTEND_PORT)"
        else
            log_warning "Frontend: ⚠️  PID actif mais port non accessible"
        fi
    else
        log_error "Frontend: ❌ Arrêté"
    fi
    
    # MCP Server (cas spécial - pas de processus permanent)
    if [ -d "$MCP_SERVER_DIR" ] && [ -d "$MCP_SERVER_DIR/venv" ]; then
        log_success "MCP Server: ✅ Configuré et prêt"
        log_info "💡 Le serveur MCP s'active automatiquement avec Claude Desktop"
    else
        log_error "MCP Server: ❌ Non configuré"
    fi
    
    echo
    echo -e "${BLUE}=== URLS D'ACCÈS ===${NC}"
    echo -e "Frontend: ${GREEN}http://localhost:$FRONTEND_PORT${NC}"
    echo -e "Backend API: ${GREEN}http://localhost:$BACKEND_PORT${NC}"
    echo -e "Backend Docs: ${GREEN}http://localhost:$BACKEND_PORT/docs${NC}"
    echo
}

# Afficher les logs
show_logs() {
    local service=${1:-"all"}
    
    # Créer le répertoire logs si nécessaire
    mkdir -p "$PROJECT_DIR/logs"
    
    case $service in
        "backend"|"b")
            log_info "Logs du backend:"
            tail -f "$PROJECT_DIR/logs/backend.log" 2>/dev/null || echo "Aucun log backend trouvé"
            ;;
        "frontend"|"f")
            log_info "Logs du frontend:"
            tail -f "$PROJECT_DIR/logs/frontend.log" 2>/dev/null || echo "Aucun log frontend trouvé"
            ;;
        "mcp"|"m")
            log_info "Logs du serveur MCP:"
            tail -f "$PROJECT_DIR/logs/mcp.log" 2>/dev/null || echo "Aucun log MCP trouvé"
            ;;
        "all"|*)
            log_info "Logs de tous les services (Ctrl+C pour arrêter):"
            echo -e "${BLUE}=== BACKEND ===${NC}"
            tail -n 10 "$PROJECT_DIR/logs/backend.log" 2>/dev/null || echo "Aucun log backend"
            echo -e "\n${CYAN}=== FRONTEND ===${NC}"
            tail -n 10 "$PROJECT_DIR/logs/frontend.log" 2>/dev/null || echo "Aucun log frontend"
            echo -e "\n${PURPLE}=== MCP ===${NC}"
            tail -n 10 "$PROJECT_DIR/logs/mcp.log" 2>/dev/null || echo "Aucun log MCP"
            ;;
    esac
}

# Fonction principale
main() {
    local command=${1:-"start"}
    
    # Créer le répertoire logs
    mkdir -p "$PROJECT_DIR/logs"
    
    case $command in
        "start"|"s")
            log_info "🚀 Démarrage de tous les services..."
            start_backend
            start_frontend
            start_mcp
            echo
            show_status
            ;;
        "stop"|"st")
            stop_all
            ;;
        "restart"|"r")
            log_info "🔄 Redémarrage de tous les services..."
            stop_all
            sleep 2
            start_backend
            start_frontend
            start_mcp
            echo
            show_status
            ;;
        "status"|"st")
            show_status
            ;;
        "logs"|"l")
            show_logs $2
            ;;
        "backend"|"b")
            case $2 in
                "start")
                    start_backend
                    ;;
                "stop")
                    stop_process "Backend" "$BACKEND_PID_FILE" $BACKEND_PORT
                    ;;
                "logs")
                    show_logs "backend"
                    ;;
                *)
                    echo "Usage: $0 backend [start|stop|logs]"
                    ;;
            esac
            ;;
        "frontend"|"f")
            case $2 in
                "start")
                    start_frontend
                    ;;
                "stop")
                    stop_process "Frontend" "$FRONTEND_PID_FILE" $FRONTEND_PORT
                    ;;
                "logs")
                    show_logs "frontend"
                    ;;
                *)
                    echo "Usage: $0 frontend [start|stop|logs]"
                    ;;
            esac
            ;;
        "mcp"|"m")
            case $2 in
                "start"|"test")
                    start_mcp
                    ;;
                "stop")
                    log_info "Le serveur MCP n'a pas de processus permanent à arrêter"
                    log_info "Il s'arrête automatiquement quand Claude Desktop se déconnecte"
                    ;;
                "logs")
                    show_logs "mcp"
                    ;;
                *)
                    echo "Usage: $0 mcp [start|test|logs]"
                    echo "  start/test: Configurer et tester le serveur MCP"
                    echo "  logs: Voir les logs MCP"
                    ;;
            esac
            ;;
        "help"|"h"|"-h"|"--help")
            echo -e "${BLUE}🚀 Script de gestion Weaviate Assistant${NC}"
            echo
            echo -e "${GREEN}Usage:${NC} $0 [COMMAND] [OPTIONS]"
            echo
            echo -e "${GREEN}Commandes principales:${NC}"
            echo -e "  ${YELLOW}start${NC}     Démarrer tous les services"
            echo -e "  ${YELLOW}stop${NC}      Arrêter tous les services"
            echo -e "  ${YELLOW}restart${NC}   Redémarrer tous les services"
            echo -e "  ${YELLOW}status${NC}    Afficher le statut des services"
            echo -e "  ${YELLOW}logs${NC}      Afficher les logs (all|backend|frontend|mcp)"
            echo
            echo -e "${GREEN}Commandes par service:${NC}"
            echo -e "  ${YELLOW}backend [start|stop|logs]${NC}   Gérer le backend"
            echo -e "  ${YELLOW}frontend [start|stop|logs]${NC}  Gérer le frontend"
            echo -e "  ${YELLOW}mcp [start|stop|logs]${NC}      Gérer le serveur MCP"
            echo
            echo -e "${GREEN}Exemples:${NC}"
            echo -e "  $0 start                    # Démarrer tout"
            echo -e "  $0 stop                     # Arrêter tout"
            echo -e "  $0 logs backend             # Voir les logs backend"
            echo -e "  $0 frontend restart         # Redémarrer le frontend"
            echo
            ;;
        *)
            log_error "Commande inconnue: $command"
            echo "Utilisez '$0 help' pour voir l'aide"
            exit 1
            ;;
    esac
}

# Gestion des signaux pour un arrêt propre
trap 'log_info "Arrêt en cours..."; stop_all; exit 0' SIGINT SIGTERM

# Exécuter la fonction principale
main "$@"
