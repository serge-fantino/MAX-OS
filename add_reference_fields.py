#!/usr/bin/env python3
"""
Script pour ajouter les champs de référence aux collections existantes
SANS détruire les données
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.config import Config
import weaviate
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def add_reference_properties():
    """Ajoute les propriétés de référence aux collections existantes"""
    print("=" * 70)
    print("🔧 AJOUT DES CHAMPS DE RÉFÉRENCE")
    print("=" * 70)
    print()
    print("Ce script va ajouter les nouveaux champs de référence:")
    print("  • Task.project (→ Project)")
    print("  • Task.persons (→ Person, multi)")
    print("  • Task.locationRef (→ Location)")
    print("  • Event.project (→ Project)")
    print("  • Event.participants (→ Person, multi)")
    print("  • Event.locationRef (→ Location)")
    print()
    print("⚠️  Les données existantes NE SERONT PAS perdues")
    print("⚠️  Les anciens champs (project_id, etc.) restent intacts")
    print()
    
    response = input("Continuer? (tapez OUI en majuscules): ")
    if response != "OUI":
        print("❌ Opération annulée")
        return
    
    print()
    print("🚀 Connexion à Weaviate...")
    
    config = Config()
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=config.WEAVIATE_URL,
        auth_credentials=weaviate.auth.AuthApiKey(config.WEAVIATE_API_KEY),
        skip_init_checks=False
    )
    
    try:
        # === TASK: Ajouter les références ===
        print("\n📝 Task: Ajout des références...")
        task_collection = client.collections.get("Task")
        
        # Ajouter project ref
        try:
            task_collection.config.add_reference(
                ref=weaviate.classes.config.ReferenceProperty(
                    name="project",
                    target_collection="Project",
                    description="Référence au projet (cross-reference)"
                )
            )
            logger.info("  ✅ Task.project ajouté")
        except Exception as e:
            if "already exists" in str(e).lower():
                logger.info("  ⏭  Task.project existe déjà")
            else:
                logger.error(f"  ❌ Erreur Task.project: {e}")
        
        # Ajouter persons ref (multi)
        try:
            task_collection.config.add_reference(
                ref=weaviate.classes.config.ReferenceProperty(
                    name="persons",
                    target_collection="Person",
                    description="Références aux personnes (multi-ref)"
                )
            )
            logger.info("  ✅ Task.persons ajouté")
        except Exception as e:
            if "already exists" in str(e).lower():
                logger.info("  ⏭  Task.persons existe déjà")
            else:
                logger.error(f"  ❌ Erreur Task.persons: {e}")
        
        # Ajouter locationRef
        try:
            task_collection.config.add_reference(
                ref=weaviate.classes.config.ReferenceProperty(
                    name="locationRef",
                    target_collection="Location",
                    description="Référence au lieu"
                )
            )
            logger.info("  ✅ Task.locationRef ajouté")
        except Exception as e:
            if "already exists" in str(e).lower():
                logger.info("  ⏭  Task.locationRef existe déjà")
            else:
                logger.error(f"  ❌ Erreur Task.locationRef: {e}")
        
        # === EVENT: Ajouter les références ===
        print("\n📅 Event: Ajout des références...")
        event_collection = client.collections.get("Event")
        
        try:
            event_collection.config.add_reference(
                ref=weaviate.classes.config.ReferenceProperty(
                    name="project",
                    target_collection="Project",
                    description="Projet lié à l'événement"
                )
            )
            logger.info("  ✅ Event.project ajouté")
        except Exception as e:
            if "already exists" in str(e).lower():
                logger.info("  ⏭  Event.project existe déjà")
            else:
                logger.error(f"  ❌ Erreur Event.project: {e}")
        
        try:
            event_collection.config.add_reference(
                ref=weaviate.classes.config.ReferenceProperty(
                    name="participants",
                    target_collection="Person",
                    description="Participants (multi-ref)"
                )
            )
            logger.info("  ✅ Event.participants ajouté")
        except Exception as e:
            if "already exists" in str(e).lower():
                logger.info("  ⏭  Event.participants existe déjà")
            else:
                logger.error(f"  ❌ Erreur Event.participants: {e}")
        
        try:
            event_collection.config.add_reference(
                ref=weaviate.classes.config.ReferenceProperty(
                    name="locationRef",
                    target_collection="Location",
                    description="Lieu de l'événement"
                )
            )
            logger.info("  ✅ Event.locationRef ajouté")
        except Exception as e:
            if "already exists" in str(e).lower():
                logger.info("  ⏭  Event.locationRef existe déjà")
            else:
                logger.error(f"  ❌ Erreur Event.locationRef: {e}")
        
        print()
        print("=" * 70)
        print("✅ TERMINÉ")
        print("=" * 70)
        print()
        print("📝 Prochaines étapes:")
        print("  1. Exécuter: python migrate_to_references.py")
        print("     → Migre les données existantes vers les nouvelles références")
        print("  2. Mettre à jour le code pour utiliser les références")
        print("  3. Tester l'application")
        print()
        
    except Exception as e:
        logger.error(f"❌ Erreur: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()


if __name__ == "__main__":
    add_reference_properties()
