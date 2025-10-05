"""
Définitions et implémentations des tools pour gérer les projets et personnes
"""
from typing import Dict, Any, Optional, List
import logging

from backend.database.weaviate_client import WeaviateClient
from backend.utils.date_parser import DateParser

logger = logging.getLogger(__name__)


class EntityTools:
    """Gestionnaire des tools pour les projets et personnes"""
    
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
            # ===== PROJETS =====
            {
                "name": "create_project",
                "description": (
                    "Crée un nouveau projet pour organiser les tâches. "
                    "Utilise ce tool quand l'utilisateur mentionne un projet, contexte ou domaine d'activité."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Nom du projet"
                        },
                        "description": {
                            "type": "string",
                            "description": "Description du projet (optionnel)"
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "normal", "high", "urgent"],
                            "description": "Priorité du projet"
                        },
                        "tags": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Tags associés au projet"
                        }
                    },
                    "required": ["name"]
                }
            },
            {
                "name": "search_projects",
                "description": (
                    "Recherche des projets par nom ou autres critères"
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Recherche par nom ou description"
                        },
                        "status": {
                            "type": "string",
                            "enum": ["active", "on_hold", "completed", "archived"],
                            "description": "Filtrer par statut"
                        }
                    }
                }
            },
            
            # ===== PERSONNES =====
            {
                "name": "create_person",
                "description": (
                    "Enregistre une nouvelle personne (contact, collègue, etc.). "
                    "Utilise ce tool quand l'utilisateur mentionne une personne qui n'existe pas encore."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Nom complet de la personne"
                        },
                        "email": {
                            "type": "string",
                            "description": "Email (optionnel)"
                        },
                        "phone": {
                            "type": "string",
                            "description": "Téléphone (optionnel)"
                        },
                        "role": {
                            "type": "string",
                            "description": "Rôle (ex: collègue, client, manager, ami)"
                        },
                        "company": {
                            "type": "string",
                            "description": "Entreprise (optionnel)"
                        },
                        "notes": {
                            "type": "string",
                            "description": "Notes sur la personne"
                        }
                    },
                    "required": ["name"]
                }
            },
            {
                "name": "search_people",
                "description": (
                    "Recherche des personnes enregistrées dans les contacts"
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Recherche par nom, email, ou autres informations"
                        },
                        "role": {
                            "type": "string",
                            "description": "Filtrer par rôle"
                        },
                        "company": {
                            "type": "string",
                            "description": "Filtrer par entreprise"
                        }
                    }
                }
            },
            
            # ===== LIEUX =====
            {
                "name": "create_location",
                "description": (
                    "Enregistre un nouveau lieu (bureau, domicile, client, magasin, etc.). "
                    "Utilise ce tool quand l'utilisateur mentionne un lieu spécifique pour une tâche."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Nom du lieu"
                        },
                        "address": {
                            "type": "string",
                            "description": "Adresse complète"
                        },
                        "type": {
                            "type": "string",
                            "description": "Type de lieu (bureau, domicile, client, magasin, restaurant, etc.)"
                        },
                        "city": {
                            "type": "string",
                            "description": "Ville"
                        },
                        "notes": {
                            "type": "string",
                            "description": "Notes (instructions d'accès, etc.)"
                        },
                        "is_favorite": {
                            "type": "boolean",
                            "description": "Lieu favori (bureau, domicile)"
                        }
                    },
                    "required": ["name"]
                }
            },
            {
                "name": "search_locations",
                "description": (
                    "Recherche des lieux enregistrés"
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Recherche par nom, adresse ou ville"
                        },
                        "type": {
                            "type": "string",
                            "description": "Filtrer par type de lieu"
                        },
                        "is_favorite": {
                            "type": "boolean",
                            "description": "Filtrer les lieux favoris"
                        }
                    }
                }
            },
            
            # ===== DÉTECTION DE CONFLITS =====
            {
                "name": "check_conflicts",
                "description": (
                    "Vérifie les conflits de planning potentiels pour une date/heure donnée. "
                    "Détecte les chevauchements de temps et les problèmes de déplacement entre lieux différents."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "date_string": {
                            "type": "string",
                            "description": "Date/heure à vérifier (ex: 'demain à 14h')"
                        },
                        "duration_minutes": {
                            "type": "integer",
                            "description": "Durée estimée en minutes (défaut: 60)"
                        },
                        "location_name": {
                            "type": "string",
                            "description": "Nom du lieu pour vérifier les déplacements"
                        }
                    },
                    "required": ["date_string"]
                }
            }
        ]
    
    def execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute un tool avec les paramètres fournis
        
        Args:
            tool_name: Nom du tool à exécuter
            tool_input: Paramètres du tool
        
        Returns:
            Résultat de l'exécution du tool
        """
        try:
            if tool_name == "create_project":
                return self._create_project(tool_input)
            elif tool_name == "search_projects":
                return self._search_projects(tool_input)
            elif tool_name == "create_person":
                return self._create_person(tool_input)
            elif tool_name == "search_people":
                return self._search_people(tool_input)
            elif tool_name == "create_location":
                return self._create_location(tool_input)
            elif tool_name == "search_locations":
                return self._search_locations(tool_input)
            elif tool_name == "check_conflicts":
                return self._check_conflicts(tool_input)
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
    
    def _create_project(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Crée un nouveau projet"""
        try:
            project_id = self.weaviate.create_project(
                name=params["name"],
                description=params.get("description"),
                priority=params.get("priority", "normal"),
                tags=params.get("tags", [])
            )
            
            project = self.weaviate.get_project_by_id(project_id)
            
            return {
                "success": True,
                "project_id": project_id,
                "project": project,
                "message": f"Projet créé: {params['name']}"
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la création du projet: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _search_projects(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Recherche des projets"""
        try:
            projects = self.weaviate.search_projects(
                query=params.get("query"),
                status=params.get("status"),
                limit=10
            )
            
            return {
                "success": True,
                "count": len(projects),
                "projects": projects
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la recherche de projets: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _create_person(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Crée une nouvelle personne"""
        try:
            person_id = self.weaviate.create_person(
                name=params["name"],
                email=params.get("email"),
                phone=params.get("phone"),
                role=params.get("role"),
                company=params.get("company"),
                notes=params.get("notes")
            )
            
            person = self.weaviate.get_person_by_id(person_id)
            
            return {
                "success": True,
                "person_id": person_id,
                "person": person,
                "message": f"Personne enregistrée: {params['name']}"
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la création de la personne: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _search_people(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Recherche des personnes"""
        try:
            people = self.weaviate.search_people(
                query=params.get("query"),
                role=params.get("role"),
                company=params.get("company"),
                limit=10
            )
            
            return {
                "success": True,
                "count": len(people),
                "people": people
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la recherche de personnes: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _create_location(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Crée un nouveau lieu"""
        try:
            location_id = self.weaviate.create_location(
                name=params["name"],
                address=params.get("address"),
                type=params.get("type"),
                city=params.get("city"),
                notes=params.get("notes"),
                is_favorite=params.get("is_favorite", False)
            )
            
            location = self.weaviate.get_location_by_id(location_id)
            
            return {
                "success": True,
                "location_id": location_id,
                "location": location,
                "message": f"Lieu enregistré: {params['name']}"
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la création du lieu: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _search_locations(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Recherche des lieux"""
        try:
            locations = self.weaviate.search_locations(
                query=params.get("query"),
                type=params.get("type"),
                is_favorite=params.get("is_favorite"),
                limit=10
            )
            
            return {
                "success": True,
                "count": len(locations),
                "locations": locations
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la recherche de lieux: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _check_conflicts(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Vérifie les conflits de planning"""
        try:
            # Parser la date
            date = self.date_parser.parse(params["date_string"])
            if not date:
                return {
                    "success": False,
                    "error": f"Impossible de parser la date: {params['date_string']}"
                }
            
            # Rechercher le lieu si nom fourni
            location_id = None
            if params.get("location_name"):
                locations = self.weaviate.search_locations(
                    query=params["location_name"],
                    limit=1
                )
                if locations:
                    location_id = locations[0]["id"]
            
            # Vérifier les conflits
            conflicts = self.weaviate.check_scheduling_conflicts(
                due_date=date,
                duration_minutes=params.get("duration_minutes", 60),
                location_id=location_id
            )
            
            return {
                "success": True,
                "has_conflicts": len(conflicts) > 0,
                "conflict_count": len(conflicts),
                "conflicts": conflicts,
                "message": f"{'⚠️ ' + str(len(conflicts)) + ' conflit(s) détecté(s)' if conflicts else '✅ Aucun conflit détecté'}"
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la vérification des conflits: {e}")
            return {
                "success": False,
                "error": str(e)
            }

