"""
Définitions et implémentations des tools pour gérer les événements
"""
from typing import Dict, Any, Optional, List
import logging
from datetime import datetime, timedelta

from backend.database.weaviate_client import WeaviateClient
from backend.utils.date_parser import DateParser

logger = logging.getLogger(__name__)


class EventTools:
    """Gestionnaire des tools pour les événements"""
    
    def __init__(self, weaviate_client: WeaviateClient):
        """
        Initialise le gestionnaire de tools
        
        Args:
            weaviate_client: Client Weaviate pour les opérations de base de données
        """
        self.weaviate = weaviate_client
        self.date_parser = DateParser()
    
    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        """
        Retourne les définitions des tools pour Claude
        
        Returns:
            Liste des définitions de tools au format Anthropic
        """
        return [
            {
                "name": "create_event",
                "description": (
                    "Crée un nouvel événement calendrier (réunion, rendez-vous, meeting, etc.). "
                    "Utilise ce tool pour des événements qui ne dépendent pas uniquement de l'utilisateur. "
                    "IMPORTANT : Un événement a TOUJOURS une date de début et une durée. "
                    "💡 Pour lier à un projet/lieu : cherche d'abord l'ID avec search_projects/search_locations, "
                    "puis crée l'événement. Le système enrichira automatiquement l'événement avec les infos complètes."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "Titre de l'événement"
                        },
                        "start_date_string": {
                            "type": "string",
                            "description": (
                                "Date/heure de début en langage naturel "
                                "(ex: 'demain 14h', 'lundi 15 octobre à 10h30')"
                            )
                        },
                        "duration_minutes": {
                            "type": "integer",
                            "description": "Durée en minutes (défaut: 60)"
                        },
                        "description": {
                            "type": "string",
                            "description": "Description de l'événement"
                        },
                        "event_type": {
                            "type": "string",
                            "enum": ["meeting", "rdv", "conference", "call", "formation", "other"],
                            "description": "Type d'événement (défaut: meeting)"
                        },
                        "location": {
                            "type": "string",
                            "description": "Lieu de l'événement (texte libre)"
                        },
                        "location_id": {
                            "type": "string",
                            "description": "ID du lieu si référencé"
                        },
                        "project_id": {
                            "type": "string",
                            "description": "ID du projet associé"
                        },
                        "person_ids": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Liste des IDs des participants"
                        },
                        "organizer": {
                            "type": "string",
                            "description": "Nom de l'organisateur"
                        },
                        "tags": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Tags associés"
                        },
                        "notes": {
                            "type": "string",
                            "description": "Notes supplémentaires"
                        }
                    },
                    "required": ["title", "start_date_string"]
                }
            },
            {
                "name": "search_events",
                "description": (
                    "Recherche des événements dans le calendrier avec filtres. "
                    "Utilise ce tool pour trouver des réunions, rendez-vous, etc. "
                    "✨ Les résultats sont ENRICHIS : event.project {name, status}, "
                    "event.participants [{name, email, role}], event.locationRef {name, city}. "
                    "Affiche ces infos enrichies pour des réponses contextuelles !"
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Requête de recherche textuelle"
                        },
                        "event_type": {
                            "type": "string",
                            "enum": ["meeting", "rdv", "conference", "call", "formation", "other"],
                            "description": "Filtrer par type d'événement"
                        },
                        "time_filter": {
                            "type": "string",
                            "description": (
                                "Filtre temporel: 'aujourd'hui', 'demain', 'cette semaine', "
                                "'ce mois', 'semaine prochaine'"
                            )
                        },
                        "project_id": {
                            "type": "string",
                            "description": "Filtrer par projet"
                        },
                        "location_id": {
                            "type": "string",
                            "description": "Filtrer par lieu"
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Nombre maximum de résultats (défaut: 20)"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "update_event",
                "description": (
                    "Met à jour un événement existant. "
                    "Peut changer la date, le lieu, les participants, etc."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "event_id": {
                            "type": "string",
                            "description": "ID de l'événement"
                        },
                        "updates": {
                            "type": "object",
                            "description": "Champs à mettre à jour",
                            "properties": {
                                "title": {"type": "string"},
                                "start_date_string": {"type": "string"},
                                "duration_minutes": {"type": "integer"},
                                "description": {"type": "string"},
                                "location": {"type": "string"},
                                "status": {
                                    "type": "string",
                                    "enum": ["confirmed", "tentative", "cancelled"]
                                },
                                "notes": {"type": "string"}
                            }
                        }
                    },
                    "required": ["event_id", "updates"]
                }
            },
            {
                "name": "delete_event",
                "description": "Supprime un événement du calendrier",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "event_id": {
                            "type": "string",
                            "description": "ID de l'événement à supprimer"
                        }
                    },
                    "required": ["event_id"]
                }
            }
        ]
    
    def execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Execute un tool avec les paramètres fournis"""
        try:
            if tool_name == "create_event":
                return self._create_event(tool_input)
            elif tool_name == "search_events":
                return self._search_events(tool_input)
            elif tool_name == "update_event":
                return self._update_event(tool_input)
            elif tool_name == "delete_event":
                return self._delete_event(tool_input)
            else:
                return {
                    "success": False,
                    "error": f"Tool inconnu: {tool_name}"
                }
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution du tool {tool_name}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _create_event(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Crée un nouvel événement"""
        try:
            # Parser la date de début
            start_date = self.date_parser.parse(params["start_date_string"])
            if not start_date:
                return {
                    "success": False,
                    "error": f"Impossible de parser la date: {params['start_date_string']}"
                }
            
            # Calculer la date de fin
            duration_minutes = params.get("duration_minutes", 60)
            end_date = start_date + timedelta(minutes=duration_minutes)
            
            # Créer l'événement
            event_id = self.weaviate.create_event(
                title=params["title"],
                start_date=start_date,
                end_date=end_date,
                description=params.get("description"),
                event_type=params.get("event_type", "meeting"),
                location=params.get("location"),
                location_id=params.get("location_id"),
                project_id=params.get("project_id"),
                person_ids=params.get("person_ids"),
                organizer=params.get("organizer"),
                tags=params.get("tags"),
                notes=params.get("notes")
            )
            
            # Récupérer l'événement créé
            event = self.weaviate.get_event_by_id(event_id)
            
            return {
                "success": True,
                "event_id": event_id,
                "event": self._format_event_for_display(event),
                "message": f"Événement créé: {params['title']}"
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la création de l'événement: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _search_events(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Recherche des événements"""
        try:
            # Parser les filtres temporels
            start_date_from = None
            start_date_to = None
            time_filter = params.get("time_filter", "").lower()
            
            from datetime import datetime
            now = datetime.now()
            
            if time_filter == "aujourd'hui" or time_filter == "today":
                start_date_from = now.replace(hour=0, minute=0, second=0, microsecond=0)
                start_date_to = now.replace(hour=23, minute=59, second=59, microsecond=999999)
            elif time_filter == "demain" or time_filter == "tomorrow":
                tomorrow = now + timedelta(days=1)
                start_date_from = tomorrow.replace(hour=0, minute=0, second=0, microsecond=0)
                start_date_to = tomorrow.replace(hour=23, minute=59, second=59, microsecond=999999)
            elif time_filter == "cette semaine" or time_filter == "this week":
                start_date_from = now
                start_date_to = now + timedelta(days=7)
            elif time_filter == "semaine prochaine" or time_filter == "next week":
                start_date_from = now + timedelta(days=7)
                start_date_to = now + timedelta(days=14)
            elif time_filter == "ce mois" or time_filter == "this month":
                start_date_from = now
                start_date_to = now + timedelta(days=30)
            
            # Rechercher
            events = self.weaviate.search_events(
                query=params.get("query"),
                event_type=params.get("event_type"),
                start_date_from=start_date_from,
                start_date_to=start_date_to,
                project_id=params.get("project_id"),
                location_id=params.get("location_id"),
                limit=params.get("limit", 20)
            )
            
            # Formater
            formatted_events = [self._format_event_for_display(e) for e in events]
            
            return {
                "success": True,
                "count": len(events),
                "events": formatted_events
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la recherche: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _update_event(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Met à jour un événement"""
        try:
            event_id = params["event_id"]
            updates = params.get("updates", {})
            
            # Parser la nouvelle date si fournie
            if "start_date_string" in updates:
                new_start = self.date_parser.parse(updates["start_date_string"])
                if new_start:
                    updates["start_date"] = new_start
                    # Recalculer end_date si durée fournie
                    if "duration_minutes" in updates:
                        updates["end_date"] = new_start + timedelta(minutes=updates["duration_minutes"])
                del updates["start_date_string"]
            
            # Mettre à jour
            self.weaviate.update_event(event_id, updates)
            
            # Récupérer l'événement mis à jour
            event = self.weaviate.get_event_by_id(event_id)
            
            return {
                "success": True,
                "event_id": event_id,
                "event": self._format_event_for_display(event),
                "message": "Événement mis à jour"
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _delete_event(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Supprime un événement"""
        try:
            event_id = params["event_id"]
            
            # Récupérer l'événement avant suppression
            event = self.weaviate.get_event_by_id(event_id)
            if not event:
                return {
                    "success": False,
                    "error": "Événement non trouvé"
                }
            
            event_title = event["title"]
            
            # Supprimer
            self.weaviate.delete_event(event_id)
            
            return {
                "success": True,
                "event_id": event_id,
                "message": f"Événement supprimé: {event_title}"
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la suppression: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _format_event_for_display(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Formate un événement pour l'affichage"""
        formatted = event.copy()
        
        # Formater les dates
        if event.get("start_date"):
            formatted["start_date_formatted"] = self.date_parser.format_datetime(event["start_date"])
            formatted["start_date_relative"] = self.date_parser.format_relative(event["start_date"])
        
        if event.get("end_date"):
            formatted["end_date_formatted"] = self.date_parser.format_datetime(event["end_date"])
        
        return formatted

