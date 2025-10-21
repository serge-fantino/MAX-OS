"""
Définition des schémas des collections Weaviate
"""
from typing import Dict, Any


class WeaviateSchemas:
    """Schémas des collections Weaviate"""
    
    @staticmethod
    def get_task_schema() -> Dict[str, Any]:
        """
        Schéma pour la collection Task
        Stocke les tâches de la todo list
        """
        return {
            "class": "Task",
            "description": "Une tâche de la todo list",
            "vectorizer": "none",  # Désactivé pour simplifier, peut être activé plus tard
            # Alternative: utiliser "text2vec-openai" avec une clé OpenAI dans le .env
            # ou "text2vec-transformers" pour un modèle local
            "properties": [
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
                    "description": "Statut de la tâche: todo, in_progress, done",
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
                    "description": "Tags associés à la tâche",
                    "indexFilterable": True
                },
                {
                    "name": "context",
                    "dataType": ["text"],
                    "description": "Contexte ou projet associé (texte libre)",
                    "indexFilterable": True,
                    "indexSearchable": True
                },
                {
                    "name": "project_id",
                    "dataType": ["text"],
                    "description": "ID du projet lié (référence à Project)",
                    "indexFilterable": True
                },
                {
                    "name": "person_ids",
                    "dataType": ["text[]"],
                    "description": "IDs des personnes liées à cette tâche",
                    "indexFilterable": True
                },
                {
                    "name": "location",
                    "dataType": ["text"],
                    "description": "Lieu de la tâche (texte libre)",
                    "indexFilterable": True,
                    "indexSearchable": True
                },
                {
                    "name": "location_id",
                    "dataType": ["text"],
                    "description": "ID du lieu lié (référence à Location)",
                    "indexFilterable": True
                },
                {
                    "name": "is_recurring",
                    "dataType": ["boolean"],
                    "description": "Indique si la tâche est récurrente",
                    "indexFilterable": True
                },
                {
                    "name": "recurrence_rule",
                    "dataType": ["text"],
                    "description": "Règle de récurrence (format iCal RRULE)"
                }
            ]
        }
    
    @staticmethod
    def get_conversation_schema() -> Dict[str, Any]:
        """
        Schéma pour la collection Conversation
        Stocke l'historique des conversations pour la mémoire à long terme
        """
        return {
            "class": "Conversation",
            "description": "Historique des conversations avec l'assistant",
            "vectorizer": "none",
            "properties": [
                {
                    "name": "timestamp",
                    "dataType": ["date"],
                    "description": "Date et heure de la conversation",
                    "indexFilterable": True
                },
                {
                    "name": "user_message",
                    "dataType": ["text"],
                    "description": "Message de l'utilisateur",
                    "indexSearchable": True
                },
                {
                    "name": "assistant_message",
                    "dataType": ["text"],
                    "description": "Réponse de l'assistant",
                    "indexSearchable": True
                },
                {
                    "name": "summary",
                    "dataType": ["text"],
                    "description": "Résumé de l'échange important",
                    "indexSearchable": True
                },
                {
                    "name": "key_points",
                    "dataType": ["text[]"],
                    "description": "Points clés extraits de la conversation"
                },
                {
                    "name": "related_task_ids",
                    "dataType": ["text[]"],
                    "description": "IDs des tâches mentionnées dans cette conversation",
                    "indexFilterable": True
                }
            ]
        }
    
    @staticmethod
    def get_project_schema() -> Dict[str, Any]:
        """
        Schéma pour la collection Project
        Stocke les projets pour organiser les tâches
        """
        return {
            "class": "Project",
            "description": "Un projet ou contexte de travail",
            "vectorizer": "none",
            "properties": [
                {
                    "name": "name",
                    "dataType": ["text"],
                    "description": "Nom du projet",
                    "indexFilterable": True,
                    "indexSearchable": True
                },
                {
                    "name": "description",
                    "dataType": ["text"],
                    "description": "Description du projet",
                    "indexSearchable": True
                },
                {
                    "name": "status",
                    "dataType": ["text"],
                    "description": "Statut du projet: active, on_hold, completed, archived",
                    "indexFilterable": True
                },
                {
                    "name": "priority",
                    "dataType": ["text"],
                    "description": "Priorité du projet: low, normal, high, urgent",
                    "indexFilterable": True
                },
                {
                    "name": "start_date",
                    "dataType": ["date"],
                    "description": "Date de début du projet",
                    "indexFilterable": True
                },
                {
                    "name": "end_date",
                    "dataType": ["date"],
                    "description": "Date de fin prévue ou réelle",
                    "indexFilterable": True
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
                    "description": "Date de dernière modification"
                },
                {
                    "name": "tags",
                    "dataType": ["text[]"],
                    "description": "Tags associés au projet",
                    "indexFilterable": True
                },
                {
                    "name": "color",
                    "dataType": ["text"],
                    "description": "Couleur pour identifier visuellement le projet"
                },
                {
                    "name": "notes",
                    "dataType": ["text"],
                    "description": "Notes additionnelles sur le projet",
                    "indexSearchable": True
                }
            ]
        }
    
    @staticmethod
    def get_person_schema() -> Dict[str, Any]:
        """
        Schéma pour la collection Person
        Stocke les personnes liées aux tâches
        """
        return {
            "class": "Person",
            "description": "Une personne (contact, collègue, etc.)",
            "vectorizer": "none",
            "properties": [
                {
                    "name": "name",
                    "dataType": ["text"],
                    "description": "Nom complet de la personne",
                    "indexFilterable": True,
                    "indexSearchable": True
                },
                {
                    "name": "email",
                    "dataType": ["text"],
                    "description": "Email de la personne",
                    "indexFilterable": True
                },
                {
                    "name": "phone",
                    "dataType": ["text"],
                    "description": "Numéro de téléphone",
                    "indexFilterable": True
                },
                {
                    "name": "role",
                    "dataType": ["text"],
                    "description": "Rôle ou fonction (collègue, client, manager, etc.)",
                    "indexFilterable": True
                },
                {
                    "name": "company",
                    "dataType": ["text"],
                    "description": "Entreprise",
                    "indexSearchable": True
                },
                {
                    "name": "notes",
                    "dataType": ["text"],
                    "description": "Notes sur la personne",
                    "indexSearchable": True
                },
                {
                    "name": "tags",
                    "dataType": ["text[]"],
                    "description": "Tags associés",
                    "indexFilterable": True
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
                    "description": "Date de dernière modification"
                }
            ]
        }
    
    @staticmethod
    def get_event_schema() -> Dict[str, Any]:
        """Schéma pour les événements (meetings, rdv, etc.)"""
        return {
            "class": "Event",
            "description": "Un événement calendrier (réunion, rendez-vous, meeting, etc.)",
            "vectorizer": "none",
            "properties": [
                {"name": "title", "dataType": ["text"], "indexFilterable": True, "indexSearchable": True},
                {"name": "description", "dataType": ["text"], "indexSearchable": True},
                {"name": "event_type", "dataType": ["text"], "indexFilterable": True},  # meeting, rdv, conference, etc.
                {"name": "start_date", "dataType": ["date"], "indexFilterable": True},  # Date/heure de début (obligatoire)
                {"name": "end_date", "dataType": ["date"], "indexFilterable": True},  # Date/heure de fin (obligatoire)
                {"name": "duration_minutes", "dataType": ["int"]},  # Durée en minutes
                {"name": "location", "dataType": ["text"], "indexSearchable": True},  # Lieu textuel
                {"name": "location_id", "dataType": ["text"], "indexFilterable": True},  # ID du lieu si référencé
                {"name": "project_id", "dataType": ["text"], "indexFilterable": True},  # Projet associé
                {"name": "person_ids", "dataType": ["text[]"], "indexFilterable": True},  # Participants
                {"name": "organizer", "dataType": ["text"]},  # Organisateur
                {"name": "status", "dataType": ["text"], "indexFilterable": True},  # confirmed, tentative, cancelled
                {"name": "is_recurring", "dataType": ["boolean"], "indexFilterable": True},
                {"name": "recurrence_rule", "dataType": ["text"]},  # Pour les événements récurrents
                {"name": "notes", "dataType": ["text"], "indexSearchable": True},
                {"name": "tags", "dataType": ["text[]"], "indexFilterable": True},
                {"name": "created_at", "dataType": ["date"], "indexFilterable": True},
                {"name": "updated_at", "dataType": ["date"]}
            ]
        }

    @staticmethod
    def get_location_schema() -> Dict[str, Any]:
        """
        Schéma pour la collection Location
        Stocke les lieux fréquents
        """
        return {
            "class": "Location",
            "description": "Un lieu (bureau, domicile, client, etc.)",
            "vectorizer": "none",
            "properties": [
                {
                    "name": "name",
                    "dataType": ["text"],
                    "description": "Nom du lieu",
                    "indexFilterable": True,
                    "indexSearchable": True
                },
                {
                    "name": "address",
                    "dataType": ["text"],
                    "description": "Adresse complète",
                    "indexSearchable": True
                },
                {
                    "name": "type",
                    "dataType": ["text"],
                    "description": "Type de lieu (bureau, domicile, client, magasin, restaurant, etc.)",
                    "indexFilterable": True
                },
                {
                    "name": "city",
                    "dataType": ["text"],
                    "description": "Ville",
                    "indexFilterable": True
                },
                {
                    "name": "postal_code",
                    "dataType": ["text"],
                    "description": "Code postal",
                    "indexFilterable": True
                },
                {
                    "name": "country",
                    "dataType": ["text"],
                    "description": "Pays",
                    "indexFilterable": True
                },
                {
                    "name": "latitude",
                    "dataType": ["number"],
                    "description": "Latitude (pour calcul de distance)"
                },
                {
                    "name": "longitude",
                    "dataType": ["number"],
                    "description": "Longitude (pour calcul de distance)"
                },
                {
                    "name": "notes",
                    "dataType": ["text"],
                    "description": "Notes sur le lieu (instructions d'accès, etc.)",
                    "indexSearchable": True
                },
                {
                    "name": "tags",
                    "dataType": ["text[]"],
                    "description": "Tags associés",
                    "indexFilterable": True
                },
                {
                    "name": "is_favorite",
                    "dataType": ["boolean"],
                    "description": "Lieu favori (bureau, domicile)",
                    "indexFilterable": True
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
                    "description": "Date de dernière modification"
                }
            ]
        }
    
    @staticmethod
    def get_mindmap_schema() -> Dict[str, Any]:
        """
        Schéma pour la collection Mindmap
        Stocke les mindmaps avec structure JSON
        """
        return {
            "class": "Mindmap",
            "description": "Collection pour stocker les mindmaps avec structure JSON",
            "vectorizer": "none",
            "properties": [
                {
                    "name": "title",
                    "dataType": ["text"],
                    "description": "Titre de la mindmap",
                    "indexSearchable": True,
                    "indexFilterable": True
                },
                {
                    "name": "description",
                    "dataType": ["text"],
                    "description": "Description de la mindmap",
                    "indexSearchable": True
                },
                {
                    "name": "mindmap_data",
                    "dataType": ["object"],
                    "description": "Structure JSON contenant nodes et links",
                    "indexSearchable": True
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
                    "description": "Date de dernière modification"
                }
            ]
        }

    
    
    @staticmethod
    def get_mindmap_schema() -> Dict[str, Any]:
        """Schéma pour les mindmaps"""
        return {
            "class": "Mindmap",
            "description": "Collection pour stocker les mindmaps avec structure JSON",
            "vectorizer": "none",
            "properties": [
                {"name": "title", "dataType": ["text"], "indexFilterable": True, "indexSearchable": True},
                {"name": "description", "dataType": ["text"], "indexSearchable": True},
                {"name": "mindmap_data", "dataType": ["text"], "indexSearchable": True},
                {"name": "created_at", "dataType": ["date"], "indexFilterable": True},
                {"name": "updated_at", "dataType": ["date"]}
            ]
        }
