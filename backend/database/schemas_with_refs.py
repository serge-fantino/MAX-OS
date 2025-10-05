"""
Nouveaux schémas Weaviate avec références cross-collection (graphe)
Migration non-destructive : les anciens champs (project_id, etc.) sont conservés
"""
from typing import Dict, Any


class WeaviateSchemasWithRefs:
    """Schémas Weaviate avec support des références natives"""
    
    @staticmethod
    def get_task_schema() -> Dict[str, Any]:
        """
        Schéma Task avec références cross-collection
        MIGRATION: Garde project_id/person_ids/location_id + ajoute project/persons/location refs
        """
        return {
            "class": "Task",
            "description": "Une tâche de la todo list avec références graphe",
            "vectorizer": "none",
            "properties": [
                # === Propriétés de base ===
                {
                    "name": "title",
                    "dataType": ["text"],
                    "description": "Titre court de la tâche",
                    "indexFilterable": True,
                    "indexSearchable": True
                },
                {
                    "name": "description",
                    "dataType": ["text"],
                    "description": "Description détaillée de la tâche",
                    "indexSearchable": True
                },
                {
                    "name": "status",
                    "dataType": ["text"],
                    "description": "Statut: todo, in_progress, done",
                    "indexFilterable": True
                },
                {
                    "name": "priority",
                    "dataType": ["text"],
                    "description": "Priorité: low, normal, high, urgent",
                    "indexFilterable": True
                },
                {
                    "name": "due_date",
                    "dataType": ["date"],
                    "description": "Date et heure d'échéance",
                    "indexFilterable": True,
                    "indexRangeFilters": True
                },
                {
                    "name": "created_at",
                    "dataType": ["date"],
                    "description": "Date de création",
                    "indexFilterable": True
                },
                {
                    "name": "updated_at",
                    "dataType": ["date"],
                    "description": "Date de dernière modification",
                    "indexFilterable": True
                },
                {
                    "name": "tags",
                    "dataType": ["text[]"],
                    "description": "Tags associés",
                    "indexFilterable": True
                },
                {
                    "name": "context",
                    "dataType": ["text"],
                    "description": "Contexte libre",
                    "indexFilterable": True,
                    "indexSearchable": True
                },
                {
                    "name": "is_recurring",
                    "dataType": ["boolean"],
                    "description": "Tâche récurrente",
                    "indexFilterable": True
                },
                {
                    "name": "recurrence_rule",
                    "dataType": ["text"],
                    "description": "Règle de récurrence (iCal RRULE)"
                },
                
                # === ANCIENS CHAMPS (conservés pour compatibilité) ===
                {
                    "name": "project_id",
                    "dataType": ["text"],
                    "description": "[DEPRECATED] ID du projet - utiliser 'project' ref",
                    "indexFilterable": True
                },
                {
                    "name": "person_ids",
                    "dataType": ["text[]"],
                    "description": "[DEPRECATED] IDs personnes - utiliser 'persons' ref",
                    "indexFilterable": True
                },
                {
                    "name": "location",
                    "dataType": ["text"],
                    "description": "Lieu textuel (texte libre)",
                    "indexFilterable": True,
                    "indexSearchable": True
                },
                {
                    "name": "location_id",
                    "dataType": ["text"],
                    "description": "[DEPRECATED] ID du lieu - utiliser 'locationRef' ref",
                    "indexFilterable": True
                },
                
                # === NOUVELLES RÉFÉRENCES (graphe natif) ===
                {
                    "name": "project",
                    "dataType": ["Project"],
                    "description": "Référence au projet (cross-reference)"
                },
                {
                    "name": "persons",
                    "dataType": ["Person"],
                    "description": "Références aux personnes (multi-ref)"
                },
                {
                    "name": "locationRef",
                    "dataType": ["Location"],
                    "description": "Référence au lieu (cross-reference)"
                }
            ]
        }
    
    @staticmethod
    def get_event_schema() -> Dict[str, Any]:
        """Schéma Event avec références"""
        return {
            "class": "Event",
            "description": "Événement avec références graphe",
            "vectorizer": "none",
            "properties": [
                {"name": "title", "dataType": ["text"], "indexFilterable": True, "indexSearchable": True},
                {"name": "description", "dataType": ["text"], "indexSearchable": True},
                {"name": "event_type", "dataType": ["text"], "indexFilterable": True},
                {"name": "start_date", "dataType": ["date"], "indexFilterable": True},
                {"name": "end_date", "dataType": ["date"], "indexFilterable": True},
                {"name": "duration_minutes", "dataType": ["int"]},
                {"name": "organizer", "dataType": ["text"]},
                {"name": "status", "dataType": ["text"], "indexFilterable": True},
                {"name": "is_recurring", "dataType": ["boolean"], "indexFilterable": True},
                {"name": "recurrence_rule", "dataType": ["text"]},
                {"name": "notes", "dataType": ["text"], "indexSearchable": True},
                {"name": "tags", "dataType": ["text[]"], "indexFilterable": True},
                {"name": "created_at", "dataType": ["date"], "indexFilterable": True},
                {"name": "updated_at", "dataType": ["date"]},
                
                # ANCIENS (compatibilité)
                {"name": "location", "dataType": ["text"], "indexSearchable": True},
                {"name": "location_id", "dataType": ["text"], "indexFilterable": True},
                {"name": "project_id", "dataType": ["text"], "indexFilterable": True},
                {"name": "person_ids", "dataType": ["text[]"], "indexFilterable": True},
                
                # NOUVELLES RÉFÉRENCES
                {
                    "name": "project",
                    "dataType": ["Project"],
                    "description": "Projet lié à l'événement"
                },
                {
                    "name": "participants",
                    "dataType": ["Person"],
                    "description": "Participants (multi-ref)"
                },
                {
                    "name": "locationRef",
                    "dataType": ["Location"],
                    "description": "Lieu de l'événement"
                }
            ]
        }
    
    @staticmethod
    def get_conversation_schema() -> Dict[str, Any]:
        """Schéma Conversation (inchangé)"""
        return {
            "class": "Conversation",
            "description": "Historique des conversations",
            "vectorizer": "none",
            "properties": [
                {"name": "timestamp", "dataType": ["date"], "indexFilterable": True},
                {"name": "user_message", "dataType": ["text"], "indexSearchable": True},
                {"name": "assistant_message", "dataType": ["text"], "indexSearchable": True},
                {"name": "summary", "dataType": ["text"], "indexSearchable": True},
                {"name": "key_points", "dataType": ["text[]"]},
                {"name": "related_task_ids", "dataType": ["text[]"], "indexFilterable": True}
            ]
        }
    
    @staticmethod
    def get_project_schema() -> Dict[str, Any]:
        """Schéma Project (inchangé - cible des références)"""
        return {
            "class": "Project",
            "description": "Un projet ou contexte de travail",
            "vectorizer": "none",
            "properties": [
                {"name": "name", "dataType": ["text"], "indexFilterable": True, "indexSearchable": True},
                {"name": "description", "dataType": ["text"], "indexSearchable": True},
                {"name": "status", "dataType": ["text"], "indexFilterable": True},
                {"name": "priority", "dataType": ["text"], "indexFilterable": True},
                {"name": "start_date", "dataType": ["date"], "indexFilterable": True},
                {"name": "end_date", "dataType": ["date"], "indexFilterable": True},
                {"name": "created_at", "dataType": ["date"], "indexFilterable": True},
                {"name": "updated_at", "dataType": ["date"]},
                {"name": "tags", "dataType": ["text[]"], "indexFilterable": True},
                {"name": "color", "dataType": ["text"]},
                {"name": "notes", "dataType": ["text"], "indexSearchable": True}
            ]
        }
    
    @staticmethod
    def get_person_schema() -> Dict[str, Any]:
        """Schéma Person (inchangé - cible des références)"""
        return {
            "class": "Person",
            "description": "Une personne (contact, collègue, etc.)",
            "vectorizer": "none",
            "properties": [
                {"name": "name", "dataType": ["text"], "indexFilterable": True, "indexSearchable": True},
                {"name": "email", "dataType": ["text"], "indexFilterable": True},
                {"name": "phone", "dataType": ["text"], "indexFilterable": True},
                {"name": "role", "dataType": ["text"], "indexFilterable": True},
                {"name": "company", "dataType": ["text"], "indexSearchable": True},
                {"name": "notes", "dataType": ["text"], "indexSearchable": True},
                {"name": "tags", "dataType": ["text[]"], "indexFilterable": True},
                {"name": "created_at", "dataType": ["date"], "indexFilterable": True},
                {"name": "updated_at", "dataType": ["date"]}
            ]
        }
    
    @staticmethod
    def get_location_schema() -> Dict[str, Any]:
        """Schéma Location (inchangé - cible des références)"""
        return {
            "class": "Location",
            "description": "Un lieu (bureau, domicile, client, etc.)",
            "vectorizer": "none",
            "properties": [
                {"name": "name", "dataType": ["text"], "indexFilterable": True, "indexSearchable": True},
                {"name": "address", "dataType": ["text"], "indexSearchable": True},
                {"name": "type", "dataType": ["text"], "indexFilterable": True},
                {"name": "city", "dataType": ["text"], "indexFilterable": True},
                {"name": "postal_code", "dataType": ["text"], "indexFilterable": True},
                {"name": "country", "dataType": ["text"], "indexFilterable": True},
                {"name": "latitude", "dataType": ["number"]},
                {"name": "longitude", "dataType": ["number"]},
                {"name": "notes", "dataType": ["text"], "indexSearchable": True},
                {"name": "tags", "dataType": ["text[]"], "indexFilterable": True},
                {"name": "is_favorite", "dataType": ["boolean"], "indexFilterable": True},
                {"name": "created_at", "dataType": ["date"], "indexFilterable": True},
                {"name": "updated_at", "dataType": ["date"]}
            ]
        }
