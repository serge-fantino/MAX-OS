#!/usr/bin/env python3
"""
Serveur web simple pour Weaviate Studio Local
Sert l'interface HTML et proxy les requêtes vers Weaviate
"""

import http.server
import socketserver
import urllib.request
import urllib.parse
import json
import os
from pathlib import Path

class WeaviateStudioHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.path.dirname(os.path.abspath(__file__)), **kwargs)
    
    def do_GET(self):
        # Si c'est une requête vers l'API Weaviate, proxy vers Weaviate
        if self.path.startswith('/api/'):
            self.proxy_to_weaviate()
        else:
            # Sinon, servir les fichiers statiques
            if self.path == '/':
                self.path = '/weaviate-studio.html'
            super().do_GET()
    
    def do_POST(self):
        if self.path.startswith('/api/'):
            self.proxy_to_weaviate()
        else:
            self.send_error(404, "Not Found")
    
    def proxy_to_weaviate(self):
        """Proxy les requêtes vers Weaviate"""
        try:
            # Construire l'URL Weaviate
            weaviate_path = self.path[4:]  # Enlever '/api'
            weaviate_url = f"http://localhost:8080{weaviate_path}"
            
            # Lire le body de la requête
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length) if content_length > 0 else None
            
            # Créer la requête vers Weaviate
            req = urllib.request.Request(
                weaviate_url,
                data=post_data,
                headers={
                    'Content-Type': self.headers.get('Content-Type', 'application/json'),
                    'User-Agent': 'Weaviate-Studio-Local/1.0'
                }
            )
            
            # Envoyer la requête
            with urllib.request.urlopen(req) as response:
                # Copier les headers de réponse
                for header, value in response.headers.items():
                    if header.lower() not in ['connection', 'transfer-encoding']:
                        self.send_header(header, value)
                
                # Envoyer le statut et les headers
                self.send_response(response.status)
                self.end_headers()
                
                # Copier le body de la réponse
                self.wfile.write(response.read())
                
        except urllib.error.HTTPError as e:
            self.send_error(e.code, f"Weaviate Error: {e.reason}")
        except urllib.error.URLError as e:
            self.send_error(503, f"Cannot connect to Weaviate: {e.reason}")
        except Exception as e:
            self.send_error(500, f"Internal Server Error: {str(e)}")
    
    def end_headers(self):
        # Ajouter les headers CORS pour permettre les requêtes depuis le navigateur
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        super().end_headers()
    
    def do_OPTIONS(self):
        # Gérer les requêtes OPTIONS pour CORS
        self.send_response(200)
        self.end_headers()

def start_studio_server(port=3001):
    """Démarrer le serveur Weaviate Studio"""
    try:
        with socketserver.TCPServer(("", port), WeaviateStudioHandler) as httpd:
            print(f"🚀 Weaviate Studio Local démarré sur http://localhost:{port}")
            print(f"📊 Interface: http://localhost:{port}")
            print(f"🔗 API Proxy: http://localhost:{port}/api/")
            print("Appuyez sur Ctrl+C pour arrêter")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Arrêt du serveur Weaviate Studio")
    except OSError as e:
        if e.errno == 48:  # Address already in use
            print(f"❌ Erreur: Le port {port} est déjà utilisé")
            print("Essayez un autre port ou arrêtez le service qui utilise ce port")
        else:
            print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    import sys
    
    port = 3001
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("❌ Port invalide. Utilisation du port par défaut: 3001")
    
    start_studio_server(port)


