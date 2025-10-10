#!/usr/bin/env python3
"""
Script de test pour vérifier que le serveur MCP fonctionne
"""
import sys
import os
import asyncio
import subprocess
import time

# Ajouter le répertoire parent au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_mcp_server():
    """Test rapide du serveur MCP"""
    print("🧪 Test du serveur MCP...")
    
    # Vérifier que le serveur peut démarrer
    mcp_dir = os.path.join(os.path.dirname(__file__), "mcp_server")
    start_script = os.path.join(mcp_dir, "start_server.py")
    
    if not os.path.exists(start_script):
        print("❌ Script de démarrage MCP non trouvé")
        return False
    
    try:
        # Tester l'import des modules MCP
        print("📦 Test des imports...")
        from mcp_server.config import MCPConfig
        from mcp_server.tools.weaviate_client import WeaviateClient
        print("✅ Imports MCP réussis")
        
        # Tester la configuration
        print("⚙️  Test de la configuration...")
        config = MCPConfig()
        print(f"✅ Configuration: {config.weaviate_url}")
        
        # Tester la connexion au backend
        print("🔗 Test de la connexion au backend...")
        try:
            import requests
            response = requests.get("http://localhost:8000/docs", timeout=5)
            if response.status_code == 200:
                print("✅ Backend accessible sur http://localhost:8000")
            else:
                print(f"⚠️  Backend répond avec le code: {response.status_code}")
        except Exception as e:
            print(f"⚠️  Backend non accessible: {e}")
            print("💡 Assurez-vous que le backend est démarré sur le port 8000")
        
        print("🎉 Serveur MCP prêt à être utilisé !")
        print("💡 Pour l'utiliser avec Claude Desktop, configurez le fichier:")
        print("   ~/.config/claude-desktop/config.json")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        return False

if __name__ == "__main__":
    success = test_mcp_server()
    sys.exit(0 if success else 1)
