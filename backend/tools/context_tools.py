"""
Tools pour gérer le contexte d'affichage (tâches visibles dans l'UI)
"""
from typing import Dict, Any, List, Optional
import logging

from backend.database.weaviate_client import WeaviateClient

logger = logging.getLogger(__name__)


class ContextTools:
    """Gestionnaire des tools pour le contexte d'affichage"""
    
    def __init__(self, weaviate_client: WeaviateClient):
        """
        Initialise le gestionnaire de contexte
        
        Args:
            weaviate_client: Client Weaviate pour les opérations de base de données
        """
        self.weaviate = weaviate_client
        self.context_task_ids: List[str] = []  # IDs des tâches à afficher
        self.context_reason: str = ""  # Raison du contexte actuel
    
    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        """
        Retourne les définitions des tools pour Claude
        
        Returns:
            Liste des définitions de tools au format Anthropic
        """
        return [
            {
                "name": "set_context_tasks",
                "description": (
                    "Définit les tâches à afficher dans le contexte visuel de l'utilisateur. "
                    "Utilise ce tool pour montrer à l'utilisateur les tâches pertinentes : "
                    "- Après avoir créé une ou plusieurs tâches "
                    "- Après avoir cherché des tâches "
                    "- Quand tu parles de tâches spécifiques "
                    "- Pour mettre en avant des tâches importantes "
                    "IMPORTANT : N'affiche que les tâches vraiment pertinentes pour la conversation en cours."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "task_ids": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": (
                                "Liste des IDs des tâches à afficher dans le contexte. "
                                "Passe une liste vide [] pour effacer le contexte."
                            )
                        },
                        "reason": {
                            "type": "string",
                            "description": (
                                "Raison pour laquelle tu affiches ces tâches "
                                "(ex: 'tâches créées', 'résultats de recherche', 'tâches du jour')"
                            )
                        }
                    },
                    "required": ["task_ids"]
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
            if tool_name == "set_context_tasks":
                return self._set_context_tasks(tool_input)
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
    
    def _set_context_tasks(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Définit les tâches à afficher dans le contexte"""
        try:
            task_ids = params.get("task_ids", [])
            reason = params.get("reason", "Tâches du contexte")
            
            # Valider que les task_ids sont des strings
            if not isinstance(task_ids, list):
                return {
                    "success": False,
                    "error": "task_ids doit être une liste"
                }
            
            # Mettre à jour le contexte
            self.context_task_ids = task_ids
            self.context_reason = reason  # Stocker la raison
            
            logger.info(f"Contexte mis à jour: {len(task_ids)} tâches ({reason})")
            
            return {
                "success": True,
                "task_ids": task_ids,
                "count": len(task_ids),
                "reason": reason,
                "message": f"Contexte mis à jour avec {len(task_ids)} tâche(s)"
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour du contexte: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_context_tasks(self) -> List[Dict[str, Any]]:
        """
        Récupère les tâches complètes du contexte actuel
        
        Returns:
            Liste des tâches complètes
        """
        tasks = []
        for task_id in self.context_task_ids:
            try:
                task = self.weaviate.get_task_by_id(task_id)
                if task:
                    tasks.append(task)
            except Exception as e:
                logger.warning(f"Tâche {task_id} non trouvée: {e}")
        
        return tasks
    
    def get_context_reason(self) -> str:
        """
        Récupère la raison du contexte actuel
        
        Returns:
            Raison du contexte (ex: "tâches du jour")
        """
        return self.context_reason
    
    def clear_context(self):
        """Efface le contexte"""
        self.context_task_ids = []
        self.context_reason = ""

