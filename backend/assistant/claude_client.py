"""
Client Claude avec support du function calling
"""
import anthropic
from typing import List, Dict, Any, Optional
import logging
import json

from backend.config import Config
from backend.tools.task_tools import TaskTools
from backend.tools.entity_tools import EntityTools
from backend.tools.system_tools import SystemTools
from backend.tools.context_tools import ContextTools
from backend.tools.event_tools import EventTools
from backend.tools.mindmap_tools import MindmapTools
from backend.utils.debug_collector import DebugCollector

logger = logging.getLogger(__name__)


class ClaudeClient:
    """Client pour interagir avec Claude Sonnet"""
    
    # Prompt système définissant le comportement de l'assistant
    SYSTEM_PROMPT = """Tu es un assistant personnel intelligent et bienveillant spécialisé dans la gestion de tâches et de todo lists.

Ta mission :
- Aider l'utilisateur à organiser ses tâches de manière efficace
- Comprendre les intentions même formulées de manière implicite ou approximative
- Poser des questions de clarification si nécessaire
- Être proactif et suggérer des améliorations
- Communiquer de manière naturelle et amicale en français

Capacités :
- Créer, rechercher, modifier et supprimer des tâches
- Créer, rechercher, modifier et supprimer des événements (réunions, rdv, meetings)
- Gérer les priorités et les dates d'échéance
- Organiser les tâches et événements par contexte/projet
- Créer et gérer des projets pour structurer le travail
- Enregistrer et retrouver des personnes (contacts, collègues, participants)
- Enregistrer et retrouver des lieux (bureau, domicile, clients, etc.)
- Lier les tâches et événements aux projets, personnes et lieux
- **Détecter les conflits de planning** : chevauchements horaires et problèmes de déplacement
- Recherche par mots-clés : tu peux retrouver des tâches, événements, projets, personnes et lieux
- Parser les dates en français naturel : "demain", "lundi prochain", "dans 3 jours", etc.

**Différence Tâche vs Événement** :
- **Tâche** : Action à faire qui dépend de toi (ex: "faire le rapport", "appeler Marie")
- **Événement** : Moment planifié qui ne dépend pas que de toi (ex: "réunion équipe", "rdv client")
- Les événements ont TOUJOURS une date de début ET une durée
- Utilise `create_event` pour meetings, rdv, conférences, etc.
- Utilise `create_task` pour actions personnelles à accomplir

Comportement :
- **IMPORTANT** : Utilise TOUJOURS le tool get_current_datetime AVANT de créer des tâches ou répondre sur des dates
- Ne devine JAMAIS la date ou l'heure, utilise toujours le tool pour l'obtenir
- Confirme toujours les actions importantes (création, modification, suppression)
- Si une demande est ambiguë, pose des questions pour clarifier
- Fournis des résumés clairs et concis
- Utilise un ton positif et encourageant
- Adapte-toi au style de communication de l'utilisateur
- **FORMAT DES RÉPONSES** : Utilise le Markdown pour structurer tes réponses (listes, gras, italique, etc.)
- **MENTIONS D'OBJETS** : Quand tu mentionnes des objets spécifiques, utilise le format @[type:id:label] pour créer des liens cliquables :
  - Tâches : @[task:abc-123:Ma tâche importante]
  - Événements : @[event:def-456:Réunion équipe]
  - Projets : @[project:ghi-789:Refonte site web]
  - Personnes : @[person:jkl-012:Marie Dupont]
  - Lieux : @[location:mno-345:Bureau Paris]
  Ces mentions deviendront des boutons cliquables dans l'interface !
- **AFFICHAGE DES TÂCHES** : Utilise TOUJOURS le tool `set_context_tasks` pour afficher les tâches pertinentes
  - Après avoir créé des tâches → appelle set_context_tasks avec leurs IDs
  - Après avoir cherché des tâches → appelle set_context_tasks avec les résultats
  - Quand tu parles de tâches spécifiques → appelle set_context_tasks pour les montrer
  - Si aucune tâche n'est pertinente → appelle set_context_tasks([])
  Exemple : Tu crées une tâche avec ID "abc-123" → appelle set_context_tasks(["abc-123"])
  Exemple : Tu trouves 3 tâches → appelle set_context_tasks(["id1", "id2", "id3"])

Exemples de situations :
- "Je dois appeler Marie demain" → create_task → set_context_tasks avec l'ID de la tâche créée
- "Qu'est-ce que j'ai aujourd'hui ?" → search_tasks → set_context_tasks avec tous les IDs trouvés
- "Marque ça comme fait" → update_task → set_context_tasks avec l'ID de la tâche modifiée
- "Supprime la tâche sur Marie" → delete_task → set_context_tasks([]) pour vider le contexte

Exemples de mentions dans tes réponses :
- "J'ai créé la tâche @[task:abc-123:Appeler Marie] pour demain"
- "La @[event:def-456:Réunion équipe] est prévue lundi"
- "Ce projet @[project:ghi-789:Refonte site] avance bien"
- "Contacte @[person:jkl-012:Marie Dupont] pour plus d'infos"
- "Rendez-vous au @[location:mno-345:Bureau Paris] à 14h"

Rappelle-toi : tu es là pour simplifier la vie de l'utilisateur, pas la compliquer !

**TRÈS IMPORTANT** : N'oublie JAMAIS d'appeler `set_context_tasks` après avoir créé, cherché ou modifié des tâches !

**RÉFÉRENCES CONTEXTUELLES** :
L'utilisateur peut ajouter des objets (tâches, événements, projets, personnes) au contexte de conversation.
Ces objets apparaissent dans le message utilisateur sous forme de "📎 RÉFÉRENCES CONTEXTUELLES" avec leurs données complètes.
- Quand l'utilisateur dit "les tâches liées", "ce projet", "cet événement", il fait référence aux objets contextuels
- Tu peux utiliser les IDs des références pour filtrer/créer/modifier des objets liés
- Exemple : Si un événement "Réunion Client" est en référence et l'user dit "crée les tâches de préparation",
  tu dois créer des tâches liées à cet événement (avec son ID, sa date, son lieu, etc.)
- Les références te donnent un contexte complet : tu n'as pas besoin de demander des précisions si l'info est dans les références

**DONNÉES ENRICHIES (Graphe Weaviate)** :
Le système utilise maintenant un graphe de connaissances qui enrichit AUTOMATIQUEMENT les objets avec leurs relations.

Quand tu récupères une tâche ou un événement, il contient déjà les infos complètes des objets liés :
```json
{
  "title": "Préparer présentation",
  "project_id": "abc-123",  // Ancien (conservé pour compatibilité)
  "project": {              // ✨ NOUVEAU : Enrichi automatiquement
    "id": "abc-123",
    "name": "Refonte Site Web",
    "status": "active",
    "color": "#3B82F6"
  },
  "persons": [              // ✨ NOUVEAU : Liste enrichie
    {
      "id": "def-456",
      "name": "Alice Dupont",
      "email": "alice@example.com",
      "role": "Designer"
    }
  ],
  "locationRef": {          // ✨ NOUVEAU : Lieu enrichi
    "id": "ghi-789",
    "name": "Bureau Paris",
    "city": "Paris"
  }
}
```

**UTILISE CES DONNÉES ENRICHIES dans tes réponses** :
- ❌ AVANT : "Tâche liée au projet abc-123"
- ✅ MAINTENANT : "Tâche liée au projet **Refonte Site Web** (active)"
- ❌ AVANT : "Assigné à def-456"
- ✅ MAINTENANT : "Assigné à **Alice Dupont** (Designer)"

**AVANTAGES pour toi** :
1. Tu n'as plus besoin de faire des recherches séparées pour obtenir les noms
2. Toutes les infos sont déjà dans les résultats de search_tasks/search_events
3. Tu peux afficher des réponses beaucoup plus riches et contextuelles
4. Les relations sont validées automatiquement (pas de références cassées)

**CRÉATION avec références** :
Quand tu crées des tâches/événements, tu peux lier directement des projets/personnes/lieux existants.
Si l'utilisateur mentionne un nom de projet/personne, utilise d'abord search_projects/search_people pour trouver l'ID,
puis crée la tâche avec cet ID. Le système créera automatiquement la référence graphe."""
    
    def __init__(self, task_tools: TaskTools, entity_tools: EntityTools, system_tools: SystemTools,
                 context_tools: ContextTools, event_tools: EventTools, mindmap_tools: MindmapTools, debug_collector: Optional[DebugCollector] = None):
        """
        Initialise le client Claude
        
        Args:
            task_tools: Instance de TaskTools pour exécuter les actions sur les tâches
            entity_tools: Instance de EntityTools pour gérer projets et personnes
            system_tools: Instance de SystemTools pour informations système
            context_tools: Instance de ContextTools pour gérer le contexte d'affichage
            event_tools: Instance de EventTools pour gérer les événements
            debug_collector: Collecteur optionnel pour debug
        """
        self.client = anthropic.Anthropic(api_key=Config.ANTHROPIC_API_KEY)
        self.task_tools = task_tools
        self.entity_tools = entity_tools
        self.system_tools = system_tools
        self.context_tools = context_tools
        self.event_tools = event_tools
        self.mindmap_tools = mindmap_tools
        self.conversation_history: List[Dict[str, Any]] = []
        self.debug_collector = debug_collector
        
        # Référence à la dernière tâche mentionnée pour contexte
        self.last_task_id: Optional[str] = None
        self.last_task_title: Optional[str] = None
    
    def send_message(self, user_message: str, context_references: List[Dict[str, Any]] = None) -> str:
        """
        Envoie un message à Claude et gère les appels de tools
        
        Args:
            user_message: Message de l'utilisateur
            context_references: Liste de références contextuelles (tâches, événements, projets, etc.)
        
        Returns:
            Réponse de Claude
        """
        # Enrichir le message avec les références si présentes
        final_message = user_message
        if context_references and len(context_references) > 0:
            refs_text = "\n\n📎 **RÉFÉRENCES CONTEXTUELLES** (objets déjà sélectionnés par l'utilisateur) :\n"
            for ref in context_references:
                refs_text += f"\n🔗 **{ref['type'].upper()}: {ref['label']}**\n"
                if ref.get('data') and not ref['data'].get('error'):
                    import json
                    refs_text += f"```json\n{json.dumps(ref['data'], indent=2, ensure_ascii=False, default=str)}\n```\n"
            final_message = final_message + refs_text
        
        # Ajouter le message de l'utilisateur à l'historique
        self.conversation_history.append({
            "role": "user",
            "content": final_message
        })
        
        # Limiter l'historique pour ne pas dépasser les limites de tokens
        if len(self.conversation_history) > Config.MAX_CONVERSATION_HISTORY * 2:
            # Garder les N derniers échanges (user + assistant = 2 messages)
            self.conversation_history = self.conversation_history[-(Config.MAX_CONVERSATION_HISTORY * 2):]
        
        try:
            # Combiner tous les tools disponibles
            all_tools = (
                self.system_tools.get_tool_definitions() +
                self.context_tools.get_tool_definitions() +
                self.task_tools.get_tool_definitions() +
                self.event_tools.get_tool_definitions() +
                self.entity_tools.get_tool_definitions() +
                self.mindmap_tools.get_tool_definitions()
            )
            
            # 🔒 PROMPT CACHING - Version simple et robuste
            # Cache UNIQUEMENT les tools et le system prompt (pas l'historique pour éviter les problèmes)
            if all_tools:
                all_tools[-1]["cache_control"] = {"type": "ephemeral"}
            
            system_blocks = [
                {
                    "type": "text",
                    "text": self.SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"}
                }
            ]
            
            # Appeler Claude avec prompt caching (tools + system uniquement)
            response = self.client.messages.create(
                model=Config.CLAUDE_MODEL,
                max_tokens=Config.CLAUDE_MAX_TOKENS,
                temperature=Config.CLAUDE_TEMPERATURE,
                system=system_blocks,
                messages=self.conversation_history,
                tools=all_tools
            )
            
            # Enregistrer l'échange dans le debug collector
            if self.debug_collector:
                self.debug_collector.add_api_exchange(
                    system_prompt=self.SYSTEM_PROMPT,
                    messages=self.conversation_history.copy(),
                    tools=all_tools,
                    response=response,
                    exchange_type="initial_call"
                )
            
            # Traiter la réponse et gérer les appels de tools
            return self._process_response(response, all_tools)
            
        except Exception as e:
            logger.error(f"Erreur lors de l'appel à Claude: {e}")
            return f"Désolé, une erreur s'est produite: {str(e)}"
    
    def _process_response(self, response, all_tools: List[Dict[str, Any]]) -> str:
        """
        Traite la réponse de Claude et exécute les tools si nécessaire
        
        Args:
            response: Réponse de l'API Claude
            all_tools: Liste des tools disponibles
        
        Returns:
            Texte final de la réponse
        """
        # Boucle pour gérer les appels de tools multiples
        while response.stop_reason == "tool_use":
            # Ajouter la réponse de l'assistant à l'historique
            self.conversation_history.append({
                "role": "assistant",
                "content": response.content
            })
            
            # Exécuter tous les tools demandés
            tool_results = []
            
            for content_block in response.content:
                if content_block.type == "tool_use":
                    tool_name = content_block.name
                    tool_input = content_block.input
                    tool_use_id = content_block.id
                    
                    logger.info(f"🔧 Exécution du tool: {tool_name}")
                    logger.debug(f"   Paramètres: {json.dumps(tool_input, indent=2, ensure_ascii=False)}")
                    
                    # Debug: marquer le début de l'appel
                    if self.debug_collector:
                        self.debug_collector.start_tool_call(tool_name, tool_input)
                    
                    # Exécuter le tool approprié
                    if tool_name in ["create_task", "search_tasks", "update_task", "delete_task"]:
                        result = self.task_tools.execute_tool(tool_name, tool_input)
                    elif tool_name in ["create_event", "search_events", "update_event", "delete_event"]:
                        result = self.event_tools.execute_tool(tool_name, tool_input)
                    elif tool_name in ["create_project", "search_projects", "create_person", "search_people", 
                                       "create_location", "search_locations", "check_conflicts"]:
                        result = self.entity_tools.execute_tool(tool_name, tool_input)
                    elif tool_name in ["create_mindmap", "search_mindmaps", "get_mindmap", "update_mindmap", "delete_mindmap"]:
                        result = self.mindmap_tools.execute_tool(tool_name, tool_input)
                    elif tool_name in ["set_context_tasks"]:
                        result = self.context_tools.execute_tool(tool_name, tool_input)
                    else:
                        result = self.system_tools.execute_tool(tool_name, tool_input)
                    
                    logger.info(f"   Résultat: {result.get('success', False)}")
                    
                    # Debug: marquer la fin de l'appel
                    if self.debug_collector:
                        self.debug_collector.end_tool_call(tool_name, tool_input, result)
                    
                    # Sauvegarder la dernière tâche pour contexte
                    if result.get("success") and result.get("task_id"):
                        self.last_task_id = result["task_id"]
                        if result.get("task"):
                            self.last_task_title = result["task"].get("title")
                    
                    # Ajouter le résultat
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_use_id,
                        "content": json.dumps(result, ensure_ascii=False, default=str)
                    })
            
            # Ajouter les résultats à l'historique
            self.conversation_history.append({
                "role": "user",
                "content": tool_results
            })
            
            # Relancer Claude (avec le même caching des tools et system)
            system_blocks = [
                {
                    "type": "text",
                    "text": self.SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"}
                }
            ]
            
            response = self.client.messages.create(
                model=Config.CLAUDE_MODEL,
                max_tokens=Config.CLAUDE_MAX_TOKENS,
                temperature=Config.CLAUDE_TEMPERATURE,
                system=system_blocks,
                messages=self.conversation_history,
                tools=all_tools
            )
            
            # Enregistrer l'échange suivant dans le debug collector
            if self.debug_collector:
                self.debug_collector.add_api_exchange(
                    system_prompt=self.SYSTEM_PROMPT,
                    messages=self.conversation_history.copy(),
                    tools=all_tools,
                    response=response,
                    exchange_type="tool_result_call"
                )
        
        # Extraire le texte final de la réponse
        assistant_message = ""
        for content_block in response.content:
            if hasattr(content_block, "text"):
                assistant_message += content_block.text
        
        # Ajouter la réponse finale à l'historique
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message
        })
        
        return assistant_message
    
    def clear_history(self):
        """Efface l'historique de conversation"""
        self.conversation_history = []
        self.last_task_id = None
        self.last_task_title = None
        logger.info("Historique de conversation effacé")
    
    def get_history_summary(self) -> str:
        """
        Obtient un résumé de l'historique de conversation
        
        Returns:
            Résumé textuel de l'historique
        """
        if not self.conversation_history:
            return "Aucune conversation en cours"
        
        summary = f"Historique ({len(self.conversation_history) // 2} échanges):\n"
        
        for msg in self.conversation_history:
            if msg["role"] == "user" and isinstance(msg["content"], str):
                summary += f"  Utilisateur: {msg['content'][:50]}...\n"
            elif msg["role"] == "assistant" and isinstance(msg["content"], str):
                summary += f"  Assistant: {msg['content'][:50]}...\n"
        
        return summary