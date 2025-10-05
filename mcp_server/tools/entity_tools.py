from typing import Dict, Any, List, Optional
from .weaviate_client import WeaviateClient

class EntityTools:
    """Outils MCP pour la gestion des entités (projets, personnes, lieux)"""
    
    def __init__(self, weaviate_client: WeaviateClient):
        self.weaviate_client = weaviate_client
    
    # === PROJETS ===
    
    async def create_project(
        self,
        name: str,
        description: str = "",
        status: str = "active",
        color: str = ""
    ) -> Dict[str, Any]:
        """
        Créer un nouveau projet
        
        Args:
            name: Nom du projet (requis)
            description: Description du projet
            status: Statut du projet (active, completed, cancelled)
            color: Couleur du projet
        
        Returns:
            dict: Résultat de la création
        """
        project_data = {
            "name": name,
            "description": description,
            "status": status,
            "color": color
        }
        
        result = await self.weaviate_client.create_project(project_data)
        
        if result.get("success", False):
            return {
                "success": True,
                "project_id": result.get("id"),
                "message": "Projet créé avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    async def search_projects(
        self,
        query: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Rechercher des projets
        
        Args:
            query: Terme de recherche
            status: Filtrer par statut
            limit: Nombre maximum de résultats
        
        Returns:
            dict: Liste des projets trouvés
        """
        filters = {"limit": limit}
        
        if query:
            filters["query"] = query
        if status:
            filters["status"] = status
        
        projects = await self.weaviate_client.search_projects(filters)
        
        return {
            "success": True,
            "projects": projects,
            "count": len(projects)
        }
    
    async def get_project(self, project_id: str) -> Dict[str, Any]:
        """Récupérer un projet par ID"""
        project = await self.weaviate_client.get_project_by_id(project_id)
        
        if project:
            return {
                "success": True,
                "project": project
            }
        else:
            return {
                "success": False,
                "error": "Projet non trouvé"
            }
    
    async def update_project(
        self,
        project_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[str] = None,
        color: Optional[str] = None
    ) -> Dict[str, Any]:
        """Modifier un projet"""
        updates = {}
        
        if name is not None:
            updates["name"] = name
        if description is not None:
            updates["description"] = description
        if status is not None:
            updates["status"] = status
        if color is not None:
            updates["color"] = color
        
        if not updates:
            return {
                "success": False,
                "error": "Aucune modification spécifiée"
            }
        
        result = await self.weaviate_client.update_project(project_id, updates)
        
        if result.get("success", False):
            return {
                "success": True,
                "message": "Projet modifié avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    async def delete_project(self, project_id: str) -> Dict[str, Any]:
        """Supprimer un projet"""
        result = await self.weaviate_client.delete_project(project_id)
        
        if result.get("success", False):
            return {
                "success": True,
                "message": "Projet supprimé avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    # === PERSONNES ===
    
    async def create_person(
        self,
        name: str,
        email: str = "",
        role: str = "",
        company: str = ""
    ) -> Dict[str, Any]:
        """
        Créer une nouvelle personne
        
        Args:
            name: Nom de la personne (requis)
            email: Email de la personne
            role: Rôle de la personne
            company: Entreprise de la personne
        
        Returns:
            dict: Résultat de la création
        """
        person_data = {
            "name": name,
            "email": email,
            "role": role,
            "company": company
        }
        
        result = await self.weaviate_client.create_person(person_data)
        
        if result.get("success", False):
            return {
                "success": True,
                "person_id": result.get("id"),
                "message": "Personne créée avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    async def search_people(
        self,
        query: Optional[str] = None,
        role: Optional[str] = None,
        company: Optional[str] = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Rechercher des personnes
        
        Args:
            query: Terme de recherche
            role: Filtrer par rôle
            company: Filtrer par entreprise
            limit: Nombre maximum de résultats
        
        Returns:
            dict: Liste des personnes trouvées
        """
        filters = {"limit": limit}
        
        if query:
            filters["query"] = query
        if role:
            filters["role"] = role
        if company:
            filters["company"] = company
        
        people = await self.weaviate_client.search_people(filters)
        
        return {
            "success": True,
            "people": people,
            "count": len(people)
        }
    
    async def get_person(self, person_id: str) -> Dict[str, Any]:
        """Récupérer une personne par ID"""
        person = await self.weaviate_client.get_person_by_id(person_id)
        
        if person:
            return {
                "success": True,
                "person": person
            }
        else:
            return {
                "success": False,
                "error": "Personne non trouvée"
            }
    
    async def update_person(
        self,
        person_id: str,
        name: Optional[str] = None,
        email: Optional[str] = None,
        role: Optional[str] = None,
        company: Optional[str] = None
    ) -> Dict[str, Any]:
        """Modifier une personne"""
        updates = {}
        
        if name is not None:
            updates["name"] = name
        if email is not None:
            updates["email"] = email
        if role is not None:
            updates["role"] = role
        if company is not None:
            updates["company"] = company
        
        if not updates:
            return {
                "success": False,
                "error": "Aucune modification spécifiée"
            }
        
        result = await self.weaviate_client.update_person(person_id, updates)
        
        if result.get("success", False):
            return {
                "success": True,
                "message": "Personne modifiée avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    async def delete_person(self, person_id: str) -> Dict[str, Any]:
        """Supprimer une personne"""
        result = await self.weaviate_client.delete_person(person_id)
        
        if result.get("success", False):
            return {
                "success": True,
                "message": "Personne supprimée avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    # === LIEUX ===
    
    async def create_location(
        self,
        name: str,
        address: str = "",
        city: str = "",
        country: str = ""
    ) -> Dict[str, Any]:
        """
        Créer un nouveau lieu
        
        Args:
            name: Nom du lieu (requis)
            address: Adresse du lieu
            city: Ville du lieu
            country: Pays du lieu
        
        Returns:
            dict: Résultat de la création
        """
        location_data = {
            "name": name,
            "address": address,
            "city": city,
            "country": country
        }
        
        result = await self.weaviate_client.create_location(location_data)
        
        if result.get("success", False):
            return {
                "success": True,
                "location_id": result.get("id"),
                "message": "Lieu créé avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    async def search_locations(
        self,
        query: Optional[str] = None,
        city: Optional[str] = None,
        country: Optional[str] = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Rechercher des lieux
        
        Args:
            query: Terme de recherche
            city: Filtrer par ville
            country: Filtrer par pays
            limit: Nombre maximum de résultats
        
        Returns:
            dict: Liste des lieux trouvés
        """
        filters = {"limit": limit}
        
        if query:
            filters["query"] = query
        if city:
            filters["city"] = city
        if country:
            filters["country"] = country
        
        locations = await self.weaviate_client.search_locations(filters)
        
        return {
            "success": True,
            "locations": locations,
            "count": len(locations)
        }
    
    async def get_location(self, location_id: str) -> Dict[str, Any]:
        """Récupérer un lieu par ID"""
        location = await self.weaviate_client.get_location_by_id(location_id)
        
        if location:
            return {
                "success": True,
                "location": location
            }
        else:
            return {
                "success": False,
                "error": "Lieu non trouvé"
            }
    
    async def update_location(
        self,
        location_id: str,
        name: Optional[str] = None,
        address: Optional[str] = None,
        city: Optional[str] = None,
        country: Optional[str] = None
    ) -> Dict[str, Any]:
        """Modifier un lieu"""
        updates = {}
        
        if name is not None:
            updates["name"] = name
        if address is not None:
            updates["address"] = address
        if city is not None:
            updates["city"] = city
        if country is not None:
            updates["country"] = country
        
        if not updates:
            return {
                "success": False,
                "error": "Aucune modification spécifiée"
            }
        
        result = await self.weaviate_client.update_location(location_id, updates)
        
        if result.get("success", False):
            return {
                "success": True,
                "message": "Lieu modifié avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    async def delete_location(self, location_id: str) -> Dict[str, Any]:
        """Supprimer un lieu"""
        result = await self.weaviate_client.delete_location(location_id)
        
        if result.get("success", False):
            return {
                "success": True,
                "message": "Lieu supprimé avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
