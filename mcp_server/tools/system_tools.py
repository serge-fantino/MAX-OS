from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from .weaviate_client import WeaviateClient

class SystemTools:
    """Outils MCP pour les fonctions système"""
    
    def __init__(self, weaviate_client: WeaviateClient):
        self.weaviate_client = weaviate_client
    
    async def get_current_datetime(self) -> Dict[str, Any]:
        """
        Obtenir la date et l'heure actuelle
        
        Returns:
            dict: Date et heure actuelles
        """
        now = datetime.now(timezone.utc)
        
        return {
            "success": True,
            "datetime": now.isoformat(),
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "timezone": "UTC",
            "timestamp": int(now.timestamp())
        }
    
    async def check_conflicts(
        self,
        start_date: str,
        duration: int = 60,
        location: Optional[str] = None,
        person_ids: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Vérifier les conflits de planning
        
        Args:
            start_date: Date de début (format ISO)
            duration: Durée en minutes
            location: Lieu à vérifier
            person_ids: Liste des IDs des personnes à vérifier
        
        Returns:
            dict: Conflits détectés
        """
        try:
            # Convertir la date de début
            start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            end_dt = start_dt.replace(minute=start_dt.minute + duration)
            
            # Rechercher les tâches et événements dans cette plage
            tasks = await self.weaviate_client.search_tasks({
                "start_date": start_dt.isoformat(),
                "end_date": end_dt.isoformat()
            })
            
            events = await self.weaviate_client.search_events({
                "start_date": start_dt.isoformat(),
                "end_date": end_dt.isoformat()
            })
            
            conflicts = []
            
            # Vérifier les conflits de temps
            for task in tasks:
                if task.get("due_date"):
                    task_dt = datetime.fromisoformat(task["due_date"].replace('Z', '+00:00'))
                    if start_dt <= task_dt <= end_dt:
                        conflicts.append({
                            "type": "task_time_conflict",
                            "object": task,
                            "message": f"Conflit avec la tâche '{task['title']}'"
                        })
            
            for event in events:
                if event.get("start_date"):
                    event_dt = datetime.fromisoformat(event["start_date"].replace('Z', '+00:00'))
                    event_end = event_dt.replace(minute=event_dt.minute + event.get("duration", 60))
                    
                    # Vérifier le chevauchement
                    if (start_dt < event_end and end_dt > event_dt):
                        conflicts.append({
                            "type": "event_time_conflict",
                            "object": event,
                            "message": f"Conflit avec l'événement '{event['title']}'"
                        })
            
            # Vérifier les conflits de lieu
            if location:
                for task in tasks:
                    if task.get("location") == location:
                        conflicts.append({
                            "type": "location_conflict",
                            "object": task,
                            "message": f"Conflit de lieu avec la tâche '{task['title']}'"
                        })
                
                for event in events:
                    if event.get("location") == location:
                        conflicts.append({
                            "type": "location_conflict",
                            "object": event,
                            "message": f"Conflit de lieu avec l'événement '{event['title']}'"
                        })
            
            # Vérifier les conflits de personnes
            if person_ids:
                for task in tasks:
                    task_persons = task.get("person_ids", [])
                    if any(pid in task_persons for pid in person_ids):
                        conflicts.append({
                            "type": "person_conflict",
                            "object": task,
                            "message": f"Conflit de personne avec la tâche '{task['title']}'"
                        })
                
                for event in events:
                    event_persons = event.get("person_ids", [])
                    if any(pid in event_persons for pid in person_ids):
                        conflicts.append({
                            "type": "person_conflict",
                            "object": event,
                            "message": f"Conflit de personne avec l'événement '{event['title']}'"
                        })
            
            return {
                "success": True,
                "conflicts": conflicts,
                "conflict_count": len(conflicts),
                "has_conflicts": len(conflicts) > 0
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Erreur lors de la vérification des conflits: {str(e)}"
            }
    
    async def set_context_tasks(
        self,
        task_ids: List[str],
        reason: str = ""
    ) -> Dict[str, Any]:
        """
        Définir le contexte des tâches à afficher
        
        Args:
            task_ids: Liste des IDs des tâches à afficher
            reason: Raison du contexte
        
        Returns:
            dict: Résultat de la définition du contexte
        """
        try:
            # Récupérer les détails des tâches
            tasks = []
            for task_id in task_ids:
                task = await self.weaviate_client.get_task_by_id(task_id)
                if task:
                    tasks.append(task)
            
            return {
                "success": True,
                "context_tasks": tasks,
                "task_count": len(tasks),
                "reason": reason,
                "message": f"Contexte défini pour {len(tasks)} tâche(s)"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Erreur lors de la définition du contexte: {str(e)}"
            }
    
    async def get_conversations(self, limit: int = 10) -> Dict[str, Any]:
        """
        Récupérer les conversations récentes
        
        Args:
            limit: Nombre maximum de conversations
        
        Returns:
            dict: Liste des conversations
        """
        try:
            conversations = await self.weaviate_client.get_recent_conversations(limit)
            
            return {
                "success": True,
                "conversations": conversations,
                "count": len(conversations)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Erreur lors de la récupération des conversations: {str(e)}"
            }
