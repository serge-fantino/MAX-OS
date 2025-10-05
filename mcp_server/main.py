#!/usr/bin/env python3
"""
Point d'entrée pour le serveur MCP Weaviate
"""
import asyncio
import logging
import sys
import os

# Ajouter le répertoire parent au path pour importer les modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp_server.server_simple import main as server_main
from mcp_server.config import MCPConfig

def setup_logging(config: MCPConfig):
    """Configuration des logs"""
    logging.basicConfig(
        level=getattr(logging, config.log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stderr),  # Logs vers stderr pour MCP
            logging.FileHandler('mcp_server.log')  # Logs vers fichier
        ]
    )

async def main():
    """Fonction principale"""
    try:
        # Charger la configuration
        config = MCPConfig()
        
        # Configurer les logs
        setup_logging(config)
        logger = logging.getLogger(__name__)
        
        logger.info("=== Démarrage du serveur MCP Weaviate ===")
        logger.info(f"Configuration: {config.to_dict()}")
        
        # Démarrer le serveur simplifié
        await server_main()
        
    except KeyboardInterrupt:
        logger.info("Arrêt du serveur MCP")
    except Exception as e:
        logger.error(f"Erreur fatale: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
