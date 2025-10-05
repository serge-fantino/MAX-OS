#!/usr/bin/env python3
"""
Script pour supprimer et recréer les collections Weaviate

⚠️  ATTENTION: Ce script SUPPRIME TOUTES LES DONNÉES ⚠️

Utilise ce script UNIQUEMENT si :
- Tu veux repartir de zéro (développement)
- Tu as changé un type de données incompatible (text → number, etc.)
- Tu veux nettoyer complètement la base

Pour ajouter simplement de nouvelles propriétés, utilise plutôt :
- migrate_schema.py (vérifie ce qui manque)
- Ou laisse l'application créer les nouvelles collections au démarrage
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.config import Config
from backend.database.weaviate_client import WeaviateClient

def main():
    print("⚠️  " + "="*60)
    print("⚠️  ATTENTION: Ce script va SUPPRIMER toutes les données !")
    print("⚠️  " + "="*60)
    
    response = input("\nÊtes-vous sûr de vouloir continuer ? (tapez 'OUI' en majuscules): ")
    
    if response != "OUI":
        print("\n✅ Opération annulée. Aucune donnée n'a été supprimée.")
        return
    
    print("\n🗑️  Suppression et recréation des collections Weaviate...")
    
    # Valider la configuration
    Config.validate()
    
    # Se connecter à Weaviate
    client = WeaviateClient()
    
    # Supprimer les collections existantes
    try:
        if client.client.collections.exists("Task"):
            client.client.collections.delete("Task")
            print("✅ Collection 'Task' supprimée")
        
        if client.client.collections.exists("Conversation"):
            client.client.collections.delete("Conversation")
            print("✅ Collection 'Conversation' supprimée")
        
        if client.client.collections.exists("Project"):
            client.client.collections.delete("Project")
            print("✅ Collection 'Project' supprimée")
        
        if client.client.collections.exists("Person"):
            client.client.collections.delete("Person")
            print("✅ Collection 'Person' supprimée")
        
        if client.client.collections.exists("Location"):
            client.client.collections.delete("Location")
            print("✅ Collection 'Location' supprimée")
        
        if client.client.collections.exists("Event"):
            client.client.collections.delete("Event")
            print("✅ Collection 'Event' supprimée")
    except Exception as e:
        print(f"⚠️  Erreur lors de la suppression: {e}")
    
    # Fermer et rouvrir pour recréer les collections
    client.close()
    print("\n🔄 Recréation des collections avec le nouveau schéma...")
    
    client = WeaviateClient()
    print("\n✅ Collections recréées avec succès !")
    print("Vous pouvez maintenant relancer l'assistant.")
    
    client.close()

if __name__ == "__main__":
    main()

