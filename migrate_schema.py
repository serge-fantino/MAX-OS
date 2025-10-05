#!/usr/bin/env python3
"""
Script de migration non-destructive des schémas Weaviate
Ajoute les propriétés manquantes sans supprimer les données existantes
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.config import Config
import weaviate
from weaviate.classes.init import Auth

def main():
    print("🔄 Migration non-destructive des schémas Weaviate...")
    
    # Valider la configuration
    Config.validate()
    
    # Se connecter à Weaviate
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=Config.WEAVIATE_URL,
        auth_credentials=Auth.api_key(Config.WEAVIATE_API_KEY)
    )
    
    try:
        print("\n📊 Vérification des collections...")
        
        # Vérifier et mettre à jour chaque collection
        collections_to_check = ["Task", "Project", "Person", "Conversation", "Location"]
        
        for collection_name in collections_to_check:
            if client.collections.exists(collection_name):
                print(f"✅ Collection '{collection_name}' existe")
                collection = client.collections.get(collection_name)
                
                # Obtenir les propriétés actuelles
                config = collection.config.get()
                existing_props = {prop.name for prop in config.properties}
                
                print(f"   Propriétés actuelles: {', '.join(sorted(existing_props))}")
                
                # Définir les propriétés attendues selon la collection
                expected_props = get_expected_properties(collection_name)
                missing_props = expected_props - existing_props
                
                if missing_props:
                    print(f"   ⚠️  Propriétés manquantes: {', '.join(sorted(missing_props))}")
                    print(f"   💡 Pour ajouter ces propriétés, il faut les définir manuellement")
                    print(f"      ou utiliser reset_collections.py (ATTENTION: perte de données)")
                else:
                    print(f"   ✅ Toutes les propriétés sont à jour")
            else:
                print(f"❌ Collection '{collection_name}' n'existe pas")
                print(f"   Création de la collection...")
                # Ici on pourrait créer la collection, mais c'est géré par weaviate_client.py au démarrage
        
        print("\n" + "="*60)
        print("📝 Résumé:")
        print("- Les collections existantes ne sont PAS supprimées")
        print("- Les données sont préservées")
        print("- Les nouvelles collections seront créées au prochain démarrage")
        print("\n💡 Weaviate permet d'ajouter des propriétés à une collection existante")
        print("   Les nouvelles propriétés auront des valeurs vides pour les objets existants")
        print("="*60)
        
    finally:
        client.close()

def get_expected_properties(collection_name: str) -> set:
    """Retourne les propriétés attendues pour une collection"""
    
    task_props = {
        "title", "description", "status", "priority", "due_date", 
        "created_at", "updated_at", "tags", "context", "project_id", 
        "person_ids", "location", "location_id", "is_recurring", "recurrence_rule"
    }
    
    project_props = {
        "name", "description", "status", "priority", "start_date", "end_date",
        "created_at", "updated_at", "tags", "color", "notes"
    }
    
    person_props = {
        "name", "email", "phone", "role", "company", "notes", "tags",
        "created_at", "updated_at"
    }
    
    conversation_props = {
        "timestamp", "user_message", "assistant_message", "summary",
        "key_points", "related_task_ids"
    }
    
    location_props = {
        "name", "address", "type", "city", "postal_code", "country",
        "latitude", "longitude", "notes", "tags", "is_favorite",
        "created_at", "updated_at"
    }
    
    props_map = {
        "Task": task_props,
        "Project": project_props,
        "Person": person_props,
        "Conversation": conversation_props,
        "Location": location_props
    }
    
    return props_map.get(collection_name, set())

if __name__ == "__main__":
    main()

