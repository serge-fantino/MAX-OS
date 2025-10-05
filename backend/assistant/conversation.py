"""
Gestionnaire de conversation pour sauvegarder et récupérer l'historique
"""
from typing import Optional, List, Dict, Any
import logging

from backend.database.weaviate_client import WeaviateClient

logger = logging.getLogger(__name__)


class ConversationManager:
    """Gestionnaire de l'historique des conversations"""
    
    def __init__(self, weaviate_client: WeaviateClient):
        """
        Initialise le gestionnaire
        
        Args:
            weaviate_client: Client Weaviate pour la persistance
        """
        self.weaviate = weaviate_client
    
    def save_exchange(
        self,
        user_message: str,
        assistant_message: str,
        related_task_ids: Optional[List[str]] = None
    ) -> str:
        """
        Sauvegarde un échange utilisateur-assistant
        
        Args:
            user_message: Message de l'utilisateur
            assistant_message: Réponse de l'assistant
            related_task_ids: IDs des tâches mentionnées
        
        Returns:
            UUID de la conversation sauvegardée
        """
        try:
            # Créer un résumé simple (première ligne du message utilisateur)
            summary = user_message.split('\n')[0][:200]
            
            conversation_id = self.weaviate.save_conversation(
                user_message=user_message,
                assistant_message=assistant_message,
                summary=summary,
                related_task_ids=related_task_ids or []
            )
            
            logger.debug(f"Conversation sauvegardée: {conversation_id}")
            return conversation_id
            
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde de la conversation: {e}")
            # Ne pas bloquer l'application si la sauvegarde échoue
            return ""
    
    def get_relevant_context(
        self,
        query: str,
        limit: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Récupère le contexte pertinent des conversations passées
        
        Args:
            query: Requête pour rechercher dans l'historique
            limit: Nombre de conversations à récupérer
        
        Returns:
            Liste des conversations pertinentes
        """
        try:
            conversations = self.weaviate.search_conversations(
                query=query,
                limit=limit
            )
            
            return conversations
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du contexte: {e}")
            return []
    
    def get_recent_context(
        self,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Récupère les conversations récentes
        
        Args:
            limit: Nombre de conversations à récupérer
        
        Returns:
            Liste des conversations récentes
        """
        try:
            conversations = self.weaviate.get_recent_conversations(limit=limit)
            return conversations
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération de l'historique: {e}")
            return []
    
    def format_context_for_prompt(
        self,
        conversations: List[Dict[str, Any]]
    ) -> str:
        """
        Formate les conversations pour inclusion dans un prompt
        
        Args:
            conversations: Liste des conversations
        
        Returns:
            Texte formaté pour le contexte
        """
        if not conversations:
            return ""
        
        context = "Contexte des conversations précédentes:\n\n"
        
        for conv in conversations:
            timestamp = conv.get("timestamp", "")
            user_msg = conv.get("user_message", "")[:100]
            assistant_msg = conv.get("assistant_message", "")[:100]
            
            context += f"[{timestamp}]\n"
            context += f"  Utilisateur: {user_msg}...\n"
            context += f"  Assistant: {assistant_msg}...\n\n"
        
        return context

