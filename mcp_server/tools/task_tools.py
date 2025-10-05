from typing import Dict, Any, List, Optional
from .weaviate_client import WeaviateClient

class TaskTools:
    """Outils MCP pour la gestion des tâches"""
    
    def __init__(self, weaviate_client: WeaviateClient):
        self.weaviate_client = weaviate_client
    
    async def create_task(
        self,
        title: str,
        description: str = "",
        priority: str = "normal",
        due_date: Optional[str] = None,
        project_id: Optional[str] = None,
        person_ids: Optional[List[str]] = None,
        location: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Créer une nouvelle tâche
        
        Args:
            title: Titre de la tâche (requis)
            description: Description de la tâche
            priority: Priorité (low, normal, high)
            due_date: Date d'échéance (format ISO)
            project_id: ID du projet associé
            person_ids: Liste des IDs des personnes assignées
            location: Lieu de la tâche
            tags: Liste des tags
        
        Returns:
            dict: Résultat de la création
        """
        task_data = {
            "title": title,
            "description": description,
            "priority": priority
        }
        
        if due_date:
            task_data["due_date"] = due_date
        if project_id:
            task_data["project_id"] = project_id
        if person_ids:
            task_data["person_ids"] = person_ids
        if location:
            task_data["location"] = location
        if tags:
            task_data["tags"] = tags
        
        result = await self.weaviate_client.create_task(task_data)
        
        if result.get("success", False):
            return {
                "success": True,
                "task_id": result.get("id"),
                "message": "Tâche créée avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    async def search_tasks(
        self,
        query: Optional[str] = None,
        priority: Optional[str] = None,
        status: Optional[str] = None,
        project_id: Optional[str] = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Rechercher des tâches
        
        Args:
            query: Terme de recherche
            priority: Filtrer par priorité
            status: Filtrer par statut
            project_id: Filtrer par projet
            limit: Nombre maximum de résultats
        
        Returns:
            dict: Liste des tâches trouvées
        """
        filters = {"limit": limit}
        
        if query:
            filters["query"] = query
        if priority:
            filters["priority"] = priority
        if status:
            filters["status"] = status
        if project_id:
            filters["project_id"] = project_id
        
        tasks = await self.weaviate_client.search_tasks(filters)
        
        return {
            "success": True,
            "tasks": tasks,
            "count": len(tasks)
        }
    
    async def get_task(self, task_id: str) -> Dict[str, Any]:
        """
        Récupérer une tâche par ID
        
        Args:
            task_id: ID de la tâche
        
        Returns:
            dict: Détails de la tâche
        """
        task = await self.weaviate_client.get_task_by_id(task_id)
        
        if task:
            return {
                "success": True,
                "task": task
            }
        else:
            return {
                "success": False,
                "error": "Tâche non trouvée"
            }
    
    async def update_task(
        self,
        task_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        priority: Optional[str] = None,
        status: Optional[str] = None,
        due_date: Optional[str] = None,
        project_id: Optional[str] = None,
        person_ids: Optional[List[str]] = None,
        location: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Modifier une tâche
        
        Args:
            task_id: ID de la tâche à modifier
            title: Nouveau titre
            description: Nouvelle description
            priority: Nouvelle priorité
            status: Nouveau statut
            due_date: Nouvelle date d'échéance
            project_id: Nouveau projet
            person_ids: Nouvelles personnes assignées
            location: Nouveau lieu
            tags: Nouveaux tags
        
        Returns:
            dict: Résultat de la modification
        """
        updates = {}
        
        if title is not None:
            updates["title"] = title
        if description is not None:
            updates["description"] = description
        if priority is not None:
            updates["priority"] = priority
        if status is not None:
            updates["status"] = status
        if due_date is not None:
            updates["due_date"] = due_date
        if project_id is not None:
            updates["project_id"] = project_id
        if person_ids is not None:
            updates["person_ids"] = person_ids
        if location is not None:
            updates["location"] = location
        if tags is not None:
            updates["tags"] = tags
        
        if not updates:
            return {
                "success": False,
                "error": "Aucune modification spécifiée"
            }
        
        result = await self.weaviate_client.update_task(task_id, updates)
        
        if result.get("success", False):
            return {
                "success": True,
                "message": "Tâche modifiée avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    async def delete_task(self, task_id: str) -> Dict[str, Any]:
        """
        Supprimer une tâche
        
        Args:
            task_id: ID de la tâche à supprimer
        
        Returns:
            dict: Résultat de la suppression
        """
        result = await self.weaviate_client.delete_task(task_id)
        
        if result.get("success", False):
            return {
                "success": True,
                "message": "Tâche supprimée avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
