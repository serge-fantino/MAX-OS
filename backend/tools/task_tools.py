"""
Définitions et implémentations des tools pour gérer les tâches
"""
from typing import Dict, Any, Optional, List
import logging
from datetime import datetime

from backend.database.weaviate_client import WeaviateClient
from backend.utils.date_parser import DateParser
from backend.utils.validators import TaskInput, TaskUpdate, SearchFilters

logger = logging.getLogger(__name__)


class TaskTools:
    """Gestionnaire des tools pour les tâches"""
    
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
                "name": "create_task",
                "description": (
                    "Crée une nouvelle tâche dans la todo list. "
                    "Utilise ce tool quand l'utilisateur veut ajouter, créer ou enregistrer une tâche. "
                    "💡 Pour lier à un projet/personne/lieu : utilise d'abord search_projects/search_people/search_locations "
                    "pour trouver l'ID, puis crée la tâche avec cet ID. Le système créera automatiquement la référence graphe."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "Titre court et descriptif de la tâche"
                        },
                        "description": {
                            "type": "string",
                            "description": "Description détaillée de la tâche (optionnel)"
                        },
                        "due_date_string": {
                            "type": "string",
                            "description": (
                                "Date d'échéance en langage naturel (ex: 'demain', 'lundi', "
                                "'dans 3 jours', '15/10/2025') ou format ISO"
                            )
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "normal", "high", "urgent"],
                            "description": "Niveau de priorité (défaut: normal)"
                        },
                        "tags": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Tags ou catégories associés à la tâche"
                        },
                        "context": {
                            "type": "string",
                            "description": "Contexte ou projet associé (ex: 'travail', 'personnel', 'projet X')"
                        },
                        "project_id": {
                            "type": "string",
                            "description": "ID du projet associé (utilise search_projects pour trouver l'ID)"
                        },
                        "person_ids": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Liste des IDs des personnes assignées (utilise search_people)"
                        },
                        "location_id": {
                            "type": "string",
                            "description": "ID du lieu (utilise search_locations)"
                        }
                    },
                    "required": ["title"]
                }
            },
            {
                "name": "search_tasks",
                "description": (
                    "Recherche des tâches dans la todo list avec recherche sémantique et filtres. "
                    "Utilise ce tool pour trouver, lister ou consulter des tâches. "
                    "✨ Les résultats sont automatiquement ENRICHIS : task.project contient {name, status, color}, "
                    "task.persons contient [{name, email, role}], task.locationRef contient {name, city}. "
                    "Utilise directement ces infos enrichies dans tes réponses !"
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": (
                                "Requête de recherche en langage naturel pour trouver des tâches "
                                "par leur contenu (ex: 'appeler', 'courses', 'Marie')"
                            )
                        },
                        "status": {
                            "type": "string",
                            "enum": ["todo", "in_progress", "done", "all"],
                            "description": "Filtrer par statut (défaut: todo)"
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "normal", "high", "urgent"],
                            "description": "Filtrer par niveau de priorité"
                        },
                        "context": {
                            "type": "string",
                            "description": "Filtrer par contexte ou projet"
                        },
                        "tags": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Filtrer par tags"
                        },
                        "time_filter": {
                            "type": "string",
                            "description": (
                                "Filtre temporel en langage naturel: 'aujourd'hui', 'demain', "
                                "'cette semaine', 'ce mois', 'en retard'"
                            )
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Nombre maximum de résultats (défaut: 20)",
                            "default": 20
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "update_task",
                "description": (
                    "Met à jour une tâche existante. Utilise ce tool pour modifier, "
                    "marquer comme terminée, changer la date, la priorité, etc."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "description": "ID de la tâche (UUID) si connu"
                        },
                        "search_query": {
                            "type": "string",
                            "description": (
                                "Description de la tâche à modifier si l'ID n'est pas connu. "
                                "Une recherche sera effectuée pour trouver la bonne tâche."
                            )
                        },
                        "updates": {
                            "type": "object",
                            "description": "Les champs à mettre à jour",
                            "properties": {
                                "title": {
                                    "type": "string",
                                    "description": "Nouveau titre"
                                },
                                "description": {
                                    "type": "string",
                                    "description": "Nouvelle description"
                                },
                                "due_date_string": {
                                    "type": "string",
                                    "description": "Nouvelle date d'échéance en langage naturel"
                                },
                                "priority": {
                                    "type": "string",
                                    "enum": ["low", "normal", "high", "urgent"],
                                    "description": "Nouvelle priorité"
                                },
                                "status": {
                                    "type": "string",
                                    "enum": ["todo", "in_progress", "done"],
                                    "description": "Nouveau statut"
                                },
                                "tags": {
                                    "type": "array",
                                    "items": {"type": "string"},
                                    "description": "Nouveaux tags (remplace les anciens)"
                                },
                                "context": {
                                    "type": "string",
                                    "description": "Nouveau contexte"
                                },
                                "project_id": {
                                    "type": "string",
                                    "description": "ID du projet associé"
                                },
                                "person_ids": {
                                    "type": "array",
                                    "items": {"type": "string"},
                                    "description": "Liste des IDs des personnes assignées"
                                },
                                "location_id": {
                                    "type": "string",
                                    "description": "ID du lieu"
                                }
                            }
                        }
                    },
                    "required": ["updates"]
                }
            },
            {
                "name": "delete_task",
                "description": (
                    "Supprime une tâche de la todo list. Utilise ce tool pour supprimer, "
                    "annuler ou retirer une tâche."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "description": "ID de la tâche (UUID) si connu"
                        },
                        "search_query": {
                            "type": "string",
                            "description": (
                                "Description de la tâche à supprimer si l'ID n'est pas connu"
                            )
                        }
                    }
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
            if tool_name == "create_task":
                return self._create_task(tool_input)
            elif tool_name == "search_tasks":
                return self._search_tasks(tool_input)
            elif tool_name == "update_task":
                return self._update_task(tool_input)
            elif tool_name == "delete_task":
                return self._delete_task(tool_input)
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
    
    def _create_task(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Crée une nouvelle tâche"""
        try:
            # Vérifier si la collection Task existe
            if not self.weaviate.client.collections.exists("Task"):
                logger.warning("Collection Task n'existe pas encore, initialisation du schéma...")
                self.weaviate._ensure_schema_exists()
                if not self.weaviate.client.collections.exists("Task"):
                    return {
                        "success": False,
                        "error": "Impossible d'initialiser le schéma Weaviate"
                    }
            # Parser la date si fournie
            due_date = None
            if params.get("due_date_string"):
                due_date = self.date_parser.parse(params["due_date_string"])
            
            # Valider les données
            task_data = TaskInput(
                title=params["title"],
                description=params.get("description"),
                due_date=due_date,
                priority=params.get("priority", "normal"),
                tags=params.get("tags", []),
                context=params.get("context")
            )
            
            # Créer la tâche dans Weaviate
            task_id = self.weaviate.create_task(
                title=task_data.title,
                description=task_data.description,
                due_date=task_data.due_date,
                priority=task_data.priority,
                status=task_data.status,
                tags=task_data.tags,
                context=task_data.context,
                project_id=params.get("project_id"),
                person_ids=params.get("person_ids", []),
                location_id=params.get("location_id")
            )
            
            # Récupérer la tâche créée pour confirmation
            task = self.weaviate.get_task_by_id(task_id)
            
            return {
                "success": True,
                "task_id": task_id,
                "task": self._format_task_for_display(task),
                "message": f"Tâche créée avec succès: {task_data.title}"
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la création de la tâche: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _search_tasks(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Recherche des tâches"""
        try:
            # Vérifier si la collection Task existe
            if not self.weaviate.client.collections.exists("Task"):
                logger.warning("Collection Task n'existe pas encore, retour d'une liste vide")
                return {
                    "success": True,
                    "tasks": [],
                    "message": "Aucune tâche trouvée (schéma non initialisé)"
                }
            # Parser les filtres temporels
            date_start = None
            date_end = None
            time_filter = params.get("time_filter", "").lower()
            
            now = datetime.now()
            
            if time_filter == "aujourd'hui" or time_filter == "today":
                date_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
                date_end = now.replace(hour=23, minute=59, second=59, microsecond=999999)
            elif time_filter == "demain" or time_filter == "tomorrow":
                tomorrow = now + timedelta(days=1)
                date_start = tomorrow.replace(hour=0, minute=0, second=0, microsecond=0)
                date_end = tomorrow.replace(hour=23, minute=59, second=59, microsecond=999999)
            elif time_filter == "cette semaine" or time_filter == "this week":
                date_start = now
                date_end = now + timedelta(days=7)
            elif time_filter == "ce mois" or time_filter == "this month":
                date_start = now
                date_end = now + timedelta(days=30)
            elif time_filter == "en retard" or time_filter == "overdue":
                date_end = now
                # Ne chercher que les tâches non terminées
                if not params.get("status"):
                    params["status"] = "todo"
            
            # Rechercher dans Weaviate
            tasks = self.weaviate.search_tasks(
                query=params.get("query"),
                status=params.get("status", "todo"),
                priority=params.get("priority"),
                context=params.get("context"),
                tags=params.get("tags"),
                date_start=date_start,
                date_end=date_end,
                limit=params.get("limit", 20)
            )
            
            # Formater les résultats
            formatted_tasks = [self._format_task_for_display(task) for task in tasks]
            
            return {
                "success": True,
                "count": len(tasks),
                "tasks": formatted_tasks
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la recherche: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _update_task(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Met à jour une tâche"""
        try:
            # Trouver la tâche
            task_id = params.get("task_id")
            
            if not task_id and params.get("search_query"):
                # Rechercher la tâche
                tasks = self.weaviate.search_tasks(
                    query=params["search_query"],
                    limit=1
                )
                if not tasks:
                    return {
                        "success": False,
                        "error": "Aucune tâche trouvée correspondant à cette description"
                    }
                task_id = tasks[0]["id"]
            
            if not task_id:
                return {
                    "success": False,
                    "error": "ID de tâche ou requête de recherche requis"
                }
            
            # Préparer les mises à jour
            updates = params.get("updates", {})
            processed_updates = {}
            
            if "title" in updates:
                processed_updates["title"] = updates["title"]
            
            if "description" in updates:
                processed_updates["description"] = updates["description"]
            
            if "due_date_string" in updates:
                due_date = self.date_parser.parse(updates["due_date_string"])
                if due_date:
                    processed_updates["due_date"] = due_date
            
            if "priority" in updates:
                processed_updates["priority"] = updates["priority"]
            
            if "status" in updates:
                processed_updates["status"] = updates["status"]
            
            if "tags" in updates:
                processed_updates["tags"] = updates["tags"]
            
            if "context" in updates:
                processed_updates["context"] = updates["context"]
            
            # Références (projet, personnes, lieu)
            if "project_id" in updates:
                processed_updates["project_id"] = updates["project_id"]
            
            if "person_ids" in updates:
                processed_updates["person_ids"] = updates["person_ids"]
            
            if "location_id" in updates:
                processed_updates["location_id"] = updates["location_id"]
            
            if "location" in updates:
                processed_updates["location"] = updates["location"]
            
            # Valider les mises à jour
            TaskUpdate(**processed_updates)
            
            # Mettre à jour dans Weaviate
            self.weaviate.update_task(task_id, processed_updates)
            
            # Récupérer la tâche mise à jour
            updated_task = self.weaviate.get_task_by_id(task_id)
            
            return {
                "success": True,
                "task_id": task_id,
                "task": self._format_task_for_display(updated_task),
                "message": "Tâche mise à jour avec succès"
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _delete_task(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Supprime une tâche"""
        try:
            # Trouver la tâche
            task_id = params.get("task_id")
            
            if not task_id and params.get("search_query"):
                # Rechercher la tâche
                tasks = self.weaviate.search_tasks(
                    query=params["search_query"],
                    limit=1
                )
                if not tasks:
                    return {
                        "success": False,
                        "error": "Aucune tâche trouvée correspondant à cette description"
                    }
                task_id = tasks[0]["id"]
                task_title = tasks[0]["title"]
            else:
                # Récupérer le titre pour confirmation
                task = self.weaviate.get_task_by_id(task_id)
                if not task:
                    return {
                        "success": False,
                        "error": "Tâche non trouvée"
                    }
                task_title = task["title"]
            
            # Supprimer la tâche
            self.weaviate.delete_task(task_id)
            
            return {
                "success": True,
                "task_id": task_id,
                "message": f"Tâche supprimée: {task_title}"
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la suppression: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _format_task_for_display(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Formate une tâche pour l'affichage
        
        Args:
            task: Données brutes de la tâche
        
        Returns:
            Tâche formatée avec dates en format lisible
        """
        formatted = task.copy()
        
        # Formater les dates
        if task.get("due_date"):
            formatted["due_date_relative"] = self.date_parser.format_relative(task["due_date"])
            formatted["due_date_formatted"] = self.date_parser.format_datetime(task["due_date"])
        
        return formatted


# Import pour le filtre temporel
from datetime import timedelta

