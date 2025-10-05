import httpx
import json
from typing import Dict, Any, List, Optional

class WeaviateClient:
    """Client simple pour communiquer avec le backend Weaviate"""
    
    def __init__(self, base_url: str, api_key: Optional[str] = None):
        self.base_url = base_url.rstrip('/')
        self.headers = {
            "Content-Type": "application/json"
        }
        if api_key:
            self.headers["Authorization"] = f"Bearer {api_key}"
    
    async def create_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Créer une tâche via l'API backend"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/tasks",
                    json=task_data,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                task = response.json()
                # Le backend retourne l'objet tâche directement
                return {"success": True, "id": task.get("id"), "task": task}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    async def search_tasks(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Rechercher des tâches via l'API backend"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/tasks",
                    params=filters or {},
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                # L'API retourne un dict avec une clé 'tasks', on extrait la liste
                if isinstance(data, dict) and 'tasks' in data:
                    return data['tasks']
                elif isinstance(data, list):
                    return data
                else:
                    return []
        except httpx.HTTPError as e:
            return []
        except Exception as e:
            return []
    
    async def get_task_by_id(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Récupérer une tâche par ID"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/tasks/{task_id}",
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError:
            return None
        except Exception:
            return None
    
    async def update_task(self, task_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Modifier une tâche"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"{self.base_url}/api/tasks/{task_id}",
                    json=updates,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                task = response.json()
                # Le backend retourne l'objet tâche directement
                return {"success": True, "task": task}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    async def delete_task(self, task_id: str) -> Dict[str, Any]:
        """Supprimer une tâche"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.base_url}/api/tasks/{task_id}",
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                return {"success": True, "message": "Tâche supprimée"}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    # === ÉVÉNEMENTS ===
    
    async def create_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Créer un événement via l'API backend"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/events",
                    json=event_data,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                event = response.json()
                # Le backend retourne l'objet événement directement
                return {"success": True, "id": event.get("id"), "event": event}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    async def search_events(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Rechercher des événements via l'API backend"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/events",
                    params=filters or {},
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                if isinstance(data, dict) and 'events' in data:
                    return data['events']
                elif isinstance(data, list):
                    return data
                else:
                    return []
        except httpx.HTTPError as e:
            return []
        except Exception as e:
            return []
    
    async def get_event_by_id(self, event_id: str) -> Optional[Dict[str, Any]]:
        """Récupérer un événement par ID"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/events/{event_id}",
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError:
            return None
        except Exception:
            return None
    
    async def update_event(self, event_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Modifier un événement"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"{self.base_url}/api/events/{event_id}",
                    json=updates,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                event = response.json()
                # Le backend retourne l'objet événement directement
                return {"success": True, "event": event}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    async def delete_event(self, event_id: str) -> Dict[str, Any]:
        """Supprimer un événement"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.base_url}/api/events/{event_id}",
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                return {"success": True, "message": "Événement supprimé"}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    # === PROJETS ===
    
    async def create_project(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """Créer un projet via l'API backend"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/projects",
                    json=project_data,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                project = response.json()
                # Le backend retourne l'objet projet directement
                return {"success": True, "id": project.get("id"), "project": project}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    async def search_projects(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Rechercher des projets via l'API backend"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/projects",
                    params=filters or {},
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                if isinstance(data, dict) and 'projects' in data:
                    return data['projects']
                elif isinstance(data, list):
                    return data
                else:
                    return []
        except httpx.HTTPError as e:
            return []
        except Exception as e:
            return []
    
    async def get_project_by_id(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Récupérer un projet par ID"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/projects/{project_id}",
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError:
            return None
        except Exception:
            return None
    
    async def update_project(self, project_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Modifier un projet"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"{self.base_url}/api/projects/{project_id}",
                    json=updates,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                project = response.json()
                # Le backend retourne l'objet projet directement
                return {"success": True, "project": project}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    async def delete_project(self, project_id: str) -> Dict[str, Any]:
        """Supprimer un projet"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.base_url}/api/projects/{project_id}",
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                return {"success": True, "message": "Projet supprimé"}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    # === PERSONNES ===
    
    async def create_person(self, person_data: Dict[str, Any]) -> Dict[str, Any]:
        """Créer une personne via l'API backend"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/people",
                    json=person_data,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                person = response.json()
                # Le backend retourne l'objet personne directement
                return {"success": True, "id": person.get("id"), "person": person}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    async def search_people(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Rechercher des personnes via l'API backend"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/people",
                    params=filters or {},
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                if isinstance(data, dict) and 'people' in data:
                    return data['people']
                elif isinstance(data, list):
                    return data
                else:
                    return []
        except httpx.HTTPError as e:
            return []
        except Exception as e:
            return []
    
    async def get_person_by_id(self, person_id: str) -> Optional[Dict[str, Any]]:
        """Récupérer une personne par ID"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/people/{person_id}",
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError:
            return None
        except Exception:
            return None
    
    async def update_person(self, person_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Modifier une personne"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"{self.base_url}/api/people/{person_id}",
                    json=updates,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                person = response.json()
                # Le backend retourne l'objet personne directement
                return {"success": True, "person": person}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    async def delete_person(self, person_id: str) -> Dict[str, Any]:
        """Supprimer une personne"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.base_url}/api/people/{person_id}",
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                return {"success": True, "message": "Personne supprimée"}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    # === LIEUX ===
    
    async def create_location(self, location_data: Dict[str, Any]) -> Dict[str, Any]:
        """Créer un lieu via l'API backend"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/locations",
                    json=location_data,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                location = response.json()
                # Le backend retourne l'objet lieu directement
                return {"success": True, "id": location.get("id"), "location": location}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    async def search_locations(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Rechercher des lieux via l'API backend"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/locations",
                    params=filters or {},
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                if isinstance(data, dict) and 'locations' in data:
                    return data['locations']
                elif isinstance(data, list):
                    return data
                else:
                    return []
        except httpx.HTTPError as e:
            return []
        except Exception as e:
            return []
    
    async def get_location_by_id(self, location_id: str) -> Optional[Dict[str, Any]]:
        """Récupérer un lieu par ID"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/locations/{location_id}",
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError:
            return None
        except Exception:
            return None
    
    async def update_location(self, location_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Modifier un lieu"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"{self.base_url}/api/locations/{location_id}",
                    json=updates,
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                location = response.json()
                # Le backend retourne l'objet lieu directement
                return {"success": True, "location": location}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    async def delete_location(self, location_id: str) -> Dict[str, Any]:
        """Supprimer un lieu"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.base_url}/api/locations/{location_id}",
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                return {"success": True, "message": "Lieu supprimé"}
        except httpx.HTTPError as e:
            return {"success": False, "error": f"HTTP Error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {e}"}
    
    # === SYSTÈME ===
    
    async def get_recent_conversations(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Récupérer les conversations récentes"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/conversations",
                    params={"limit": limit},
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                if isinstance(data, dict) and 'conversations' in data:
                    return data['conversations']
                elif isinstance(data, list):
                    return data
                else:
                    return []
        except httpx.HTTPError as e:
            return []
        except Exception as e:
            return []
