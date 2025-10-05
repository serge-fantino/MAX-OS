#!/bin/bash
# Script de démarrage rapide de l'assistant

echo "🚀 Démarrage de l'assistant conversationnel..."
echo ""

# Vérifier que l'environnement virtuel est activé
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "⚠️  L'environnement virtuel n'est pas activé"
    echo "Exécutez: source venv/bin/activate"
    exit 1
fi

# Vérifier que le fichier .env existe
if [ ! -f .env ]; then
    echo "❌ Fichier .env non trouvé"
    echo "Créez-le à partir de env.template:"
    echo "  cp env.template .env"
    echo "  nano .env  # puis remplissez vos clés API"
    exit 1
fi

# Ajouter le répertoire courant au PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Lancer l'assistant
python3 -m backend.main

