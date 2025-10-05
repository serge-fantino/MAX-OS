#!/usr/bin/env python3
"""
Script de migration des IDs texte vers les références natives Weaviate
Migration NON-DESTRUCTIVE : conserve les anciens champs
"""
import sys
import os
from datetime import datetime

# Ajouter le répertoire parent au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.database.weaviate_client import WeaviateClient
from backend.config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def migrate_task_references(client: WeaviateClient):
    """Migre les références des tâches: project_id → project, person_ids → persons, location_id → locationRef"""
    logger.info("🔄 Migration des tâches...")
    
    tasks_collection = client.client.collections.get("Task")
    tasks = tasks_collection.query.fetch_objects(limit=10000)
    
    migrated = 0
    skipped = 0
    errors = 0
    
    for task in tasks.objects:
        try:
            refs = {}
            
            # Migrer project_id → project
            project_id = task.properties.get("project_id")
            if project_id and project_id.strip():
                # Vérifier que le projet existe
                try:
                    project = client.get_project_by_id(project_id)
                    if project:
                        refs["project"] = project_id
                        logger.debug(f"  ✓ Task {task.uuid}: project_id → project ref")
                    else:
                        logger.warning(f"  ⚠ Task {task.uuid}: project {project_id} not found")
                except Exception as e:
                    logger.warning(f"  ⚠ Task {task.uuid}: error checking project {project_id}: {e}")
            
            # Migrer person_ids → persons (multi-ref)
            person_ids = task.properties.get("person_ids")
            if person_ids and isinstance(person_ids, list) and len(person_ids) > 0:
                valid_persons = []
                for person_id in person_ids:
                    if person_id and person_id.strip():
                        try:
                            person = client.get_person_by_id(person_id)
                            if person:
                                valid_persons.append(person_id)
                            else:
                                logger.warning(f"  ⚠ Task {task.uuid}: person {person_id} not found")
                        except Exception as e:
                            logger.warning(f"  ⚠ Task {task.uuid}: error checking person {person_id}: {e}")
                
                if valid_persons:
                    refs["persons"] = valid_persons
                    logger.debug(f"  ✓ Task {task.uuid}: person_ids → persons refs ({len(valid_persons)} persons)")
            
            # Migrer location_id → locationRef
            location_id = task.properties.get("location_id")
            if location_id and location_id.strip():
                try:
                    location = client.get_location_by_id(location_id)
                    if location:
                        refs["locationRef"] = location_id
                        logger.debug(f"  ✓ Task {task.uuid}: location_id → locationRef")
                    else:
                        logger.warning(f"  ⚠ Task {task.uuid}: location {location_id} not found")
                except Exception as e:
                    logger.warning(f"  ⚠ Task {task.uuid}: error checking location {location_id}: {e}")
            
            # Mettre à jour si des références ont été trouvées
            if refs:
                tasks_collection.data.update(
                    uuid=task.uuid,
                    references=refs
                )
                migrated += 1
                logger.info(f"  ✅ Task {task.uuid}: {len(refs)} reference(s) added")
            else:
                skipped += 1
                logger.debug(f"  ⏭ Task {task.uuid}: no valid references to migrate")
                
        except Exception as e:
            errors += 1
            logger.error(f"  ❌ Error migrating task {task.uuid}: {str(e)}")
    
    logger.info(f"📊 Tasks: {migrated} migrated, {skipped} skipped, {errors} errors (total: {len(tasks.objects)})")
    return migrated, skipped, errors


def migrate_event_references(client: WeaviateClient):
    """Migre les références des événements"""
    logger.info("🔄 Migration des événements...")
    
    events_collection = client.client.collections.get("Event")
    events = events_collection.query.fetch_objects(limit=10000)
    
    migrated = 0
    skipped = 0
    errors = 0
    
    for event in events.objects:
        try:
            refs = {}
            
            # Migrer project_id → project
            project_id = event.properties.get("project_id")
            if project_id and project_id.strip():
                try:
                    project = client.get_project_by_id(project_id)
                    if project:
                        refs["project"] = project_id
                        logger.debug(f"  ✓ Event {event.uuid}: project_id → project ref")
                except Exception as e:
                    logger.warning(f"  ⚠ Event {event.uuid}: error checking project: {e}")
            
            # Migrer person_ids → participants
            person_ids = event.properties.get("person_ids")
            if person_ids and isinstance(person_ids, list) and len(person_ids) > 0:
                valid_persons = []
                for person_id in person_ids:
                    if person_id and person_id.strip():
                        try:
                            person = client.get_person_by_id(person_id)
                            if person:
                                valid_persons.append(person_id)
                        except Exception as e:
                            logger.warning(f"  ⚠ Event {event.uuid}: error checking person: {e}")
                
                if valid_persons:
                    refs["participants"] = valid_persons
                    logger.debug(f"  ✓ Event {event.uuid}: person_ids → participants ({len(valid_persons)})")
            
            # Migrer location_id → locationRef
            location_id = event.properties.get("location_id")
            if location_id and location_id.strip():
                try:
                    location = client.get_location_by_id(location_id)
                    if location:
                        refs["locationRef"] = location_id
                        logger.debug(f"  ✓ Event {event.uuid}: location_id → locationRef")
                except Exception as e:
                    logger.warning(f"  ⚠ Event {event.uuid}: error checking location: {e}")
            
            if refs:
                events_collection.data.update(
                    uuid=event.uuid,
                    references=refs
                )
                migrated += 1
                logger.info(f"  ✅ Event {event.uuid}: {len(refs)} reference(s) added")
            else:
                skipped += 1
                logger.debug(f"  ⏭ Event {event.uuid}: no valid references")
                
        except Exception as e:
            errors += 1
            logger.error(f"  ❌ Error migrating event {event.uuid}: {str(e)}")
    
    logger.info(f"📊 Events: {migrated} migrated, {skipped} skipped, {errors} errors (total: {len(events.objects)})")
    return migrated, skipped, errors


def main():
    """Point d'entrée principal"""
    print("=" * 70)
    print("🔄 MIGRATION VERS LES RÉFÉRENCES WEAVIATE")
    print("=" * 70)
    print()
    print("Ce script va migrer les IDs texte vers des références natives:")
    print("  • Task.project_id → Task.project (référence)")
    print("  • Task.person_ids → Task.persons (multi-référence)")
    print("  • Task.location_id → Task.locationRef (référence)")
    print("  • Event: migrations similaires")
    print()
    print("⚠️  IMPORTANT:")
    print("  • Migration NON-DESTRUCTIVE: les anciens champs sont conservés")
    print("  • Les références invalides seront ignorées avec warning")
    print("  • Vous pouvez relancer ce script plusieurs fois")
    print()
    
    response = input("Continuer? (tapez OUI en majuscules): ")
    if response != "OUI":
        print("❌ Migration annulée")
        return
    
    print()
    print("🚀 Démarrage de la migration...")
    print()
    
    try:
        # Connexion à Weaviate
        config = Config()
        client = WeaviateClient()
        
        # Migration des tâches
        task_migrated, task_skipped, task_errors = migrate_task_references(client)
        print()
        
        # Migration des événements
        event_migrated, event_skipped, event_errors = migrate_event_references(client)
        print()
        
        # Résumé
        print("=" * 70)
        print("✅ MIGRATION TERMINÉE")
        print("=" * 70)
        print(f"Tasks:  {task_migrated} migrated, {task_skipped} skipped, {task_errors} errors")
        print(f"Events: {event_migrated} migrated, {event_skipped} skipped, {event_errors} errors")
        print()
        
        total_migrated = task_migrated + event_migrated
        total_errors = task_errors + event_errors
        
        if total_errors > 0:
            print(f"⚠️  {total_errors} erreur(s) - consultez les logs ci-dessus")
        else:
            print("🎉 Aucune erreur !")
        
        print()
        print("📝 Prochaines étapes:")
        print("  1. Vérifier que les références sont correctes dans Weaviate")
        print("  2. Mettre à jour le code pour utiliser les références")
        print("  3. Tester l'application")
        print("  4. Optionnel: supprimer les anciens champs (project_id, etc.)")
        print()
        
    except Exception as e:
        logger.error(f"❌ Erreur fatale: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
