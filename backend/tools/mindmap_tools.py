"""
Outils pour gérer les mindmaps avec Claude
"""
from typing import Dict, Any, List


class MindmapTools:
    """Outils pour créer et gérer des mindmaps"""
    
    def __init__(self, weaviate_client):
        self.weaviate_client = weaviate_client
        
        # Définition des outils
        self.tools = [
            {
                "name": "create_mindmap",
                "description": """Crée une nouvelle mindmap avec des nœuds et des liens.
                
La structure mindmap_data doit contenir:
- nodes: liste de nœuds avec {id, label, type, position: {x, y}, color, size, object_reference: {type, id}}
- links: liste de liens avec {id, source, target, label, color, width}

Exemple de mindmap_data:
{
    "nodes": [
        {
            "id": "node_1",
            "label": "Projet Refonte",
            "type": "project",
            "position": {"x": 0, "y": 0},
            "color": "#FF5733",
            "size": 25,
            "object_reference": {"type": "project", "id": "proj_123"}
        },
        {
            "id": "node_2",
            "label": "Tâche Design",
            "type": "task",
            "position": {"x": 200, "y": 100},
            "color": "#33FF57",
            "size": 15,
            "object_reference": {"type": "task", "id": "task_456"}
        }
    ],
    "links": [
        {
            "id": "link_1",
            "source": "node_1",
            "target": "node_2",
            "label": "contient",
            "color": "#333333",
            "width": 2
        }
    ]
}""",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "Titre de la mindmap"
                        },
                        "description": {
                            "type": "string",
                            "description": "Description de la mindmap"
                        },
                        "mindmap_data": {
                            "type": "object",
                            "description": "Structure JSON avec nodes et links",
                            "properties": {
                                "nodes": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "id": {"type": "string"},
                                            "label": {"type": "string"},
                                            "type": {"type": "string"},
                                            "position": {
                                                "type": "object",
                                                "properties": {
                                                    "x": {"type": "number"},
                                                    "y": {"type": "number"}
                                                }
                                            },
                                            "color": {"type": "string"},
                                            "size": {"type": "number"},
                                            "object_reference": {
                                                "type": "object",
                                                "properties": {
                                                    "type": {"type": "string"},
                                                    "id": {"type": "string"}
                                                }
                                            }
                                        }
                                    }
                                },
                                "links": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "id": {"type": "string"},
                                            "source": {"type": "string"},
                                            "target": {"type": "string"},
                                            "label": {"type": "string"},
                                            "color": {"type": "string"},
                                            "width": {"type": "number"}
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "required": ["title", "mindmap_data"]
                }
            },
            {
                "name": "search_mindmaps",
                "description": "Recherche des mindmaps par titre ou description",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Terme de recherche (optionnel, vide pour tout)"
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Nombre maximum de résultats",
                            "default": 20
                        }
                    }
                }
            },
            {
                "name": "get_mindmap",
                "description": "Récupère une mindmap spécifique par son ID",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "mindmap_id": {
                            "type": "string",
                            "description": "ID de la mindmap"
                        }
                    },
                    "required": ["mindmap_id"]
                }
            },
            {
                "name": "update_mindmap",
                "description": "Met à jour une mindmap existante",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "mindmap_id": {
                            "type": "string",
                            "description": "ID de la mindmap à mettre à jour"
                        },
                        "updates": {
                            "type": "object",
                            "description": "Champs à mettre à jour",
                            "properties": {
                                "title": {"type": "string"},
                                "description": {"type": "string"},
                                "mindmap_data": {"type": "object"}
                            }
                        }
                    },
                    "required": ["mindmap_id", "updates"]
                }
            },
            {
                "name": "delete_mindmap",
                "description": "Supprime une mindmap",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "mindmap_id": {
                            "type": "string",
                            "description": "ID de la mindmap à supprimer"
                        }
                    },
                    "required": ["mindmap_id"]
                }
            }
        ]
    
    def execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Exécute un outil de mindmap"""
        if tool_name == "create_mindmap":
            return self._create_mindmap(tool_input)
        elif tool_name == "search_mindmaps":
            return self._search_mindmaps(tool_input)
        elif tool_name == "get_mindmap":
            return self._get_mindmap(tool_input)
        elif tool_name == "update_mindmap":
            return self._update_mindmap(tool_input)
        elif tool_name == "delete_mindmap":
            return self._delete_mindmap(tool_input)
        else:
            return {"success": False, "error": f"Outil inconnu: {tool_name}"}
    
    def _create_mindmap(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Crée une nouvelle mindmap"""
        try:
            mindmap_id = self.weaviate_client.create_mindmap(
                title=params["title"],
                description=params.get("description", ""),
                mindmap_data=params.get("mindmap_data", {"nodes": [], "links": []})
            )
            
            mindmap = self.weaviate_client.get_mindmap_by_id(mindmap_id)
            
            return {
                "success": True,
                "mindmap_id": mindmap_id,
                "mindmap": mindmap
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _search_mindmaps(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Recherche des mindmaps"""
        try:
            mindmaps = self.weaviate_client.search_mindmaps(
                query=params.get("query", ""),
                limit=params.get("limit", 20)
            )
            
            return {
                "success": True,
                "mindmaps": mindmaps,
                "count": len(mindmaps)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _get_mindmap(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Récupère une mindmap par ID"""
        try:
            mindmap = self.weaviate_client.get_mindmap_by_id(params["mindmap_id"])
            
            if mindmap:
                return {"success": True, "mindmap": mindmap}
            else:
                return {"success": False, "error": "Mindmap non trouvée"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _update_mindmap(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Met à jour une mindmap"""
        try:
            mindmap = self.weaviate_client.update_mindmap(
                mindmap_id=params["mindmap_id"],
                updates=params["updates"]
            )
            
            return {"success": True, "mindmap": mindmap}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _delete_mindmap(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Supprime une mindmap"""
        try:
            success = self.weaviate_client.delete_mindmap(params["mindmap_id"])
            
            return {"success": success}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        """
        Retourne les définitions des tools pour Claude
        
        Returns:
            Liste des définitions de tools au format Anthropic
        """
        return [
            {
                "name": "create_mindmap",
                "description": """Crée une nouvelle mindmap avec des nœuds et des liens.
                
La structure mindmap_data doit contenir:
- nodes: liste de nœuds avec {id, label, type, position: {x, y}, color, size, object_reference: {type, id}}
- links: liste de liens avec {id, source, target, label, color, width}

Exemple de mindmap_data:
{
    "nodes": [
        {
            "id": "node_1",
            "label": "Projet Refonte",
            "type": "project",
            "position": {"x": 0, "y": 0},
            "color": "#FF5733",
            "size": 25,
            "object_reference": {"type": "project", "id": "proj_123"}
        }
    ],
    "links": []
}""",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string", "description": "Titre de la mindmap"},
                        "description": {"type": "string", "description": "Description de la mindmap"},
                        "mindmap_data": {
                            "type": "object",
                            "description": "Structure JSON de la mindmap (nodes et links)",
                            "properties": {
                                "nodes": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "id": {"type": "string"},
                                            "label": {"type": "string"},
                                            "type": {"type": "string", "enum": ["task", "event", "project", "person", "location", "generic"]},
                                            "position": {"type": "object", "properties": {"x": {"type": "number"}, "y": {"type": "number"}}},
                                            "color": {"type": "string"},
                                            "size": {"type": "number"},
                                            "object_reference": {
                                                "type": "object",
                                                "properties": {
                                                    "type": {"type": "string", "enum": ["task", "event", "project", "person", "location"]},
                                                    "id": {"type": "string"}
                                                }
                                            }
                                        },
                                        "required": ["id", "label", "type"]
                                    }
                                },
                                "links": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "id": {"type": "string"},
                                            "source": {"type": "string"},
                                            "target": {"type": "string"},
                                            "label": {"type": "string"},
                                            "color": {"type": "string"},
                                            "width": {"type": "number"}
                                        },
                                        "required": ["id", "source", "target"]
                                    }
                                }
                            },
                            "required": ["nodes", "links"]
                        }
                    },
                    "required": ["title"]
                }
            },
            {
                "name": "search_mindmaps",
                "description": "Recherche des mindmaps par titre ou description",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Terme de recherche pour le titre ou la description de la mindmap"},
                        "limit": {"type": "integer", "description": "Nombre maximum de résultats à retourner"}
                    }
                }
            },
            {
                "name": "get_mindmap",
                "description": "Récupère une mindmap spécifique par son ID",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "mindmap_id": {"type": "string", "description": "ID de la mindmap à récupérer"}
                    },
                    "required": ["mindmap_id"]
                }
            },
            {
                "name": "update_mindmap",
                "description": "Met à jour une mindmap existante. Les 'updates' peuvent inclure 'title', 'description', ou 'mindmap_data'",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "mindmap_id": {"type": "string", "description": "ID de la mindmap à mettre à jour"},
                        "updates": {
                            "type": "object",
                            "properties": {
                                "title": {"type": "string", "description": "Nouveau titre de la mindmap"},
                                "description": {"type": "string", "description": "Nouvelle description de la mindmap"},
                                "mindmap_data": {
                                    "type": "object",
                                    "description": "Nouvelle structure JSON de la mindmap (nodes et links)"
                                }
                            }
                        }
                    },
                    "required": ["mindmap_id", "updates"]
                }
            },
            {
                "name": "delete_mindmap",
                "description": "Supprime une mindmap par son ID",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "mindmap_id": {"type": "string", "description": "ID de la mindmap à supprimer"}
                    },
                    "required": ["mindmap_id"]
                }
            }
        ]

