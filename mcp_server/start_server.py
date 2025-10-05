#!/usr/bin/env python3
"""
Script d'entrée pour le serveur MCP Weaviate
"""
import sys
import os
import asyncio
import logging

# Ajouter le répertoire parent au path pour importer les modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp_server.server_complete import main

if __name__ == "__main__":
    asyncio.run(main())
