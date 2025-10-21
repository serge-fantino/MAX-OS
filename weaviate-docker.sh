#!/bin/bash

# Script de gestion Weaviate Docker avec Studio
# Usage: ./weaviate-docker.sh [start|stop|restart|status|logs|studio|clean]

set -e

# Couleurs pour les logs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonction de log
log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" >&2
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Vérifier que Docker est installé et en cours d'exécution
check_docker() {
    if ! command -v docker &> /dev/null; then
        error "Docker n'est pas installé. Veuillez installer Docker Desktop pour Mac."
        exit 1
    fi
    
    if ! docker info &> /dev/null; then
        error "Docker n'est pas en cours d'exécution. Veuillez démarrer Docker Desktop."
        exit 1
    fi
}

# Créer les répertoires nécessaires
setup_directories() {
    log "Création des répertoires..."
    mkdir -p weaviate_data
    success "Répertoires créés"
}

# Démarrer Weaviate
start_weaviate() {
    log "Démarrage de Weaviate avec Studio..."
    check_docker
    setup_directories
    
    # Arrêter les conteneurs existants s'ils existent
    docker-compose down 2>/dev/null || true
    
    # Démarrer les services
    docker-compose up -d
    
    # Attendre que Weaviate soit prêt
    log "Attente du démarrage de Weaviate..."
    local max_attempts=30
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -s http://localhost:8080/v1/meta > /dev/null 2>&1; then
            success "Weaviate démarré avec succès !"
            break
        fi
        
        if [ $attempt -eq $max_attempts ]; then
            error "Timeout: Weaviate n'a pas démarré dans les temps"
            docker-compose logs weaviate
            exit 1
        fi
        
        echo -n "."
        sleep 2
        ((attempt++))
    done
    
    # Afficher les informations de connexion
    echo
    success "🎉 Weaviate est prêt !"
    echo
    echo "📊 Services disponibles :"
    echo "  • Weaviate API: http://localhost:8080"
    echo "  • Weaviate Studio: http://localhost:3001"
    echo "  • API Docs: http://localhost:8080/v1/schema"
    echo
    echo "🔧 Commandes utiles :"
    echo "  • Voir les logs: ./weaviate-docker.sh logs"
    echo "  • Statut: ./weaviate-docker.sh status"
    echo "  • Arrêter: ./weaviate-docker.sh stop"
}

# Arrêter Weaviate
stop_weaviate() {
    log "Arrêt de Weaviate..."
    docker-compose down
    success "Weaviate arrêté"
}

# Redémarrer Weaviate
restart_weaviate() {
    log "Redémarrage de Weaviate..."
    stop_weaviate
    sleep 2
    start_weaviate
}

# Afficher le statut
show_status() {
    log "Statut des services Weaviate..."
    echo
    
    # Statut des conteneurs
    if docker-compose ps | grep -q "Up"; then
        success "Services actifs :"
        docker-compose ps
        echo
        
        # Test de connectivité
        if curl -s http://localhost:8080/v1/meta > /dev/null 2>&1; then
            success "✅ Weaviate API accessible"
        else
            warning "⚠️  Weaviate API non accessible"
        fi
        
        if curl -s http://localhost:3001 > /dev/null 2>&1; then
            success "✅ Weaviate Studio accessible"
        else
            warning "⚠️  Weaviate Studio non accessible"
        fi
        
        echo
        echo "📊 URLs :"
        echo "  • Weaviate: http://localhost:8080"
        echo "  • Studio: http://localhost:3001"
        
    else
        warning "Aucun service Weaviate en cours d'exécution"
    fi
}

# Afficher les logs
show_logs() {
    local service=${1:-""}
    
    if [ -n "$service" ]; then
        log "Logs de $service..."
        docker-compose logs -f "$service"
    else
        log "Logs de tous les services..."
        docker-compose logs -f
    fi
}

# Démarrer Weaviate Studio
start_studio() {
    log "Démarrage de Weaviate Studio..."
    
    # Vérifier si le serveur est déjà en cours d'exécution
    if curl -s http://localhost:3001 > /dev/null 2>&1; then
        success "Weaviate Studio est déjà en cours d'exécution"
        open_studio
        return
    fi
    
    # Démarrer le serveur en arrière-plan
    nohup python3 weaviate-studio-server.py > weaviate-studio.log 2>&1 &
    local studio_pid=$!
    echo $studio_pid > weaviate-studio.pid
    
    # Attendre que le serveur démarre
    local max_attempts=10
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -s http://localhost:3001 > /dev/null 2>&1; then
            success "Weaviate Studio démarré avec succès (PID: $studio_pid)"
            open_studio
            return
        fi
        
        if [ $attempt -eq $max_attempts ]; then
            error "Timeout: Weaviate Studio n'a pas démarré dans les temps"
            return
        fi
        
        echo -n "."
        sleep 1
        ((attempt++))
    done
}

# Arrêter Weaviate Studio
stop_studio() {
    log "Arrêt de Weaviate Studio..."
    
    if [ -f weaviate-studio.pid ]; then
        local studio_pid=$(cat weaviate-studio.pid)
        if kill -0 $studio_pid 2>/dev/null; then
            kill $studio_pid
            success "Weaviate Studio arrêté (PID: $studio_pid)"
        else
            warning "Weaviate Studio n'était pas en cours d'exécution"
        fi
        rm -f weaviate-studio.pid
    else
        warning "Fichier PID non trouvé"
    fi
}

# Ouvrir Weaviate Studio
open_studio() {
    log "Ouverture de Weaviate Studio..."
    
    if curl -s http://localhost:3001 > /dev/null 2>&1; then
        success "Ouverture de http://localhost:3001"
        if command -v open &> /dev/null; then
            open http://localhost:3001
        else
            echo "Ouvrez manuellement: http://localhost:3001"
        fi
    else
        error "Weaviate Studio n'est pas accessible. Vérifiez qu'il est démarré."
    fi
}

# Nettoyer les données
clean_data() {
    warning "⚠️  Cette action va supprimer TOUTES les données Weaviate !"
    read -p "Êtes-vous sûr ? (oui/non): " confirm
    
    if [ "$confirm" = "oui" ]; then
        log "Nettoyage des données..."
        docker-compose down -v
        rm -rf weaviate_data/*
        success "Données supprimées"
    else
        log "Opération annulée"
    fi
}

# Afficher l'aide
show_help() {
    echo "Usage: $0 [COMMANDE]"
    echo
    echo "Commandes disponibles :"
    echo "  start     Démarrer Weaviate avec Studio"
    echo "  stop      Arrêter Weaviate et Studio"
    echo "  restart   Redémarrer Weaviate et Studio"
    echo "  status    Afficher le statut des services"
    echo "  logs      Afficher les logs (optionnel: nom du service)"
    echo "  studio    Démarrer et ouvrir Weaviate Studio"
    echo "  studio-stop Arrêter Weaviate Studio"
    echo "  clean     Supprimer toutes les données (DANGEREUX)"
    echo "  help      Afficher cette aide"
    echo
    echo "Exemples :"
    echo "  $0 start"
    echo "  $0 logs weaviate"
    echo "  $0 studio"
    echo "  $0 studio-stop"
}

# Gestion des arguments
case "${1:-help}" in
    start)
        start_weaviate
        start_studio
        ;;
    stop)
        stop_studio
        stop_weaviate
        ;;
    restart)
        stop_studio
        restart_weaviate
        start_studio
        ;;
    status)
        show_status
        ;;
    logs)
        show_logs "$2"
        ;;
    studio)
        start_studio
        ;;
    studio-stop)
        stop_studio
        ;;
    clean)
        stop_studio
        clean_data
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        error "Commande inconnue: $1"
        show_help
        exit 1
        ;;
esac
