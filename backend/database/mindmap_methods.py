"""
Méthodes CRUD pour les mindmaps à ajouter à WeaviateClient
"""
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import uuid

def create_mindmap(self, title: str, description: str = "", mindmap_data: Dict[str, Any] = None) -> str:
    """
    Crée une nouvelle mindmap
    
    Args:
        title: Titre de la mindmap
        description: Description de la mindmap
        mindmap_data: Structure JSON avec nodes et links
        
    Returns:
        ID de la mindmap créée
    """
    if mindmap_data is None:
        mindmap_data = {"nodes": [], "links": []}
    
    mindmaps = self.client.collections.get("Mindmap")
    
    now = datetime.now(timezone.utc)
    
    mindmap_id = mindmaps.data.insert(
        properties={
            "title": title,
            "description": description,
            "mindmap_data": mindmap_data,
            "created_at": now,
            "updated_at": now
        }
    )
    
    return str(mindmap_id)

def search_mindmaps(self, query: str = "", limit: int = 20) -> List[Dict[str, Any]]:
    """
    Recherche des mindmaps par titre ou description
    
    Args:
        query: Terme de recherche
        limit: Nombre maximum de résultats
        
    Returns:
        Liste des mindmaps trouvées
    """
    mindmaps = self.client.collections.get("Mindmap")
    
    if query:
        results = mindmaps.query.bm25(
            query=query,
            limit=limit
        )
    else:
        results = mindmaps.query.fetch_objects(limit=limit)
    
    mindmap_list = []
    for obj in results.objects:
        mindmap_list.append({
            "id": str(obj.uuid),
            **obj.properties
        })
    
    return mindmap_list

def get_mindmap_by_id(self, mindmap_id: str) -> Optional[Dict[str, Any]]:
    """
    Récupère une mindmap par son ID
    
    Args:
        mindmap_id: ID de la mindmap
        
    Returns:
        Mindmap trouvée ou None
    """
    mindmaps = self.client.collections.get("Mindmap")
    
    try:
        obj = mindmaps.query.fetch_object_by_id(mindmap_id)
        if obj:
            return {
                "id": str(obj.uuid),
                **obj.properties
            }
    except Exception:
        pass
    
    return None

def update_mindmap(self, mindmap_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
    """
    Met à jour une mindmap
    
    Args:
        mindmap_id: ID de la mindmap
        updates: Dictionnaire des champs à mettre à jour
        
    Returns:
        Mindmap mise à jour
    """
    mindmaps = self.client.collections.get("Mindmap")
    
    # Filtrer les champs non modifiables
    allowed_fields = ["title", "description", "mindmap_data"]
    filtered_updates = {k: v for k, v in updates.items() if k in allowed_fields}
    
    # Ajouter la date de mise à jour
    filtered_updates["updated_at"] = datetime.now(timezone.utc)
    
    # Mettre à jour
    mindmaps.data.update(
        uuid=mindmap_id,
        properties=filtered_updates
    )
    
    # Retourner l'objet mis à jour
    return self.get_mindmap_by_id(mindmap_id)

def delete_mindmap(self, mindmap_id: str) -> bool:
    """
    Supprime une mindmap
    
    Args:
        mindmap_id: ID de la mindmap à supprimer
        
    Returns:
        True si supprimé, False sinon
    """
    mindmaps = self.client.collections.get("Mindmap")
    
    try:
        mindmaps.data.delete_by_id(mindmap_id)
        return True
    except Exception:
        return False

