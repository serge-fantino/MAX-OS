#!/usr/bin/env python3
"""
Script de test simple pour le serveur MCP
"""
import asyncio
import json
import sys
import os

# Ajouter le répertoire parent au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp_server.config import MCPConfig
from mcp_server.tools.weaviate_client import WeaviateClient
from mcp_server.tools.task_tools import TaskTools

async def test_weaviate_client():
    """Test du client Weaviate"""
    print("=== Test du client Weaviate ===")
    
    config = MCPConfig()
    client = WeaviateClient(config.weaviate_url, config.weaviate_api_key)
    
    # Test de recherche de tâches
    print("Test de recherche de tâches...")
    tasks = await client.search_tasks()
    print(f"Tâches trouvées: {len(tasks)}")
    print(f"Type de tasks: {type(tasks)}")
    print(f"Contenu de tasks: {tasks}")
    
    if tasks and isinstance(tasks, list) and len(tasks) > 0:
        print("Première tâche:")
        print(json.dumps(tasks[0], indent=2, ensure_ascii=False))
    else:
        print("Aucune tâche trouvée ou format inattendu")
    
    return True

async def test_task_tools():
    """Test des outils de tâches"""
    print("\n=== Test des outils de tâches ===")
    
    config = MCPConfig()
    client = WeaviateClient(config.weaviate_url, config.weaviate_api_key)
    task_tools = TaskTools(client)
    
    # Test de recherche
    print("Test de recherche de tâches...")
    result = await task_tools.search_tasks(limit=5)
    print(f"Résultat: {result}")
    
    return True

async def main():
    """Fonction principale de test"""
    try:
        print("Démarrage des tests MCP...")
        
        # Test du client Weaviate
        await test_weaviate_client()
        
        # Test des outils de tâches
        await test_task_tools()
        
        print("\n✅ Tous les tests sont passés !")
        
    except Exception as e:
        print(f"\n❌ Erreur lors des tests: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
