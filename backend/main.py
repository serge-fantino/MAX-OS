#!/usr/bin/env python3
"""
Point d'entrée principal de l'assistant conversationnel
Interface CLI pour interagir avec l'assistant
"""
import sys
import os
import logging
from colorama import Fore, Style, init as colorama_init

# Ajouter le répertoire parent au path si nécessaire
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.config import Config
from backend.database.weaviate_client import WeaviateClient
from backend.tools.task_tools import TaskTools
from backend.tools.entity_tools import EntityTools
from backend.tools.system_tools import SystemTools
from backend.tools.context_tools import ContextTools
from backend.tools.event_tools import EventTools
from backend.tools.mindmap_tools import MindmapTools
from backend.assistant.claude_client import ClaudeClient
from backend.assistant.conversation import ConversationManager


# Initialiser colorama pour les couleurs dans le terminal
colorama_init(autoreset=True)

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('assistant.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class AssistantCLI:
    """Interface en ligne de commande pour l'assistant"""
    
    def __init__(self):
        """Initialise l'assistant et tous ses composants"""
        self.weaviate_client = None
        self.claude_client = None
        self.conversation_manager = None
        self.is_running = False
    
    def start(self):
        """Démarre l'assistant"""
        try:
            # Afficher le banner
            self._print_banner()
            
            # Valider la configuration
            print(f"{Fore.YELLOW}🔧 Validation de la configuration...")
            Config.validate()
            print(f"{Fore.GREEN}✅ Configuration validée")
            
            # Initialiser Weaviate
            print(f"{Fore.YELLOW}🔗 Connexion à Weaviate...")
            self.weaviate_client = WeaviateClient()
            
            # Initialiser les composants
            print(f"{Fore.YELLOW}🤖 Initialisation de Claude...")
            task_tools = TaskTools(self.weaviate_client)
            entity_tools = EntityTools(self.weaviate_client)
            system_tools = SystemTools()
            context_tools = ContextTools(self.weaviate_client)
            event_tools = EventTools(self.weaviate_client)
            mindmap_tools = MindmapTools(self.weaviate_client)
            # Pas de debug collector pour le CLI
            self.claude_client = ClaudeClient(task_tools, entity_tools, system_tools, context_tools, event_tools, mindmap_tools, debug_collector=None)
            self.conversation_manager = ConversationManager(self.weaviate_client)
            
            print(f"{Fore.GREEN}✅ Assistant prêt !\n")
            
            # Démarrer la boucle de conversation
            self._run_conversation_loop()
            
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}👋 Interruption par l'utilisateur")
            self._shutdown()
        except Exception as e:
            logger.error(f"Erreur fatale: {e}")
            print(f"\n{Fore.RED}❌ Erreur: {e}")
            self._shutdown()
            sys.exit(1)
    
    def _print_banner(self):
        """Affiche le banner de démarrage"""
        banner = f"""
{Fore.CYAN}╔═══════════════════════════════════════════════════════╗
║                                                       ║
║     🤖  Assistant Conversationnel avec Mémoire       ║
║                                                       ║
║     Propulsé par Claude Sonnet + Weaviate            ║
║                                                       ║
╚═══════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
        print(banner)
    
    def _run_conversation_loop(self):
        """Boucle principale de conversation"""
        self.is_running = True
        
        # Message de bienvenue
        print(f"{Fore.CYAN}💬 Bonjour ! Je suis votre assistant personnel.")
        print(f"{Fore.CYAN}   Je peux vous aider à gérer vos tâches.\n")
        print(f"{Fore.YELLOW}💡 Tapez 'aide' pour voir les commandes disponibles")
        print(f"{Fore.YELLOW}💡 Tapez 'quitter' ou 'exit' pour sortir\n")
        
        while self.is_running:
            try:
                # Afficher le prompt
                user_input = input(f"{Fore.GREEN}Vous: {Style.RESET_ALL}").strip()
                
                if not user_input:
                    continue
                
                # Commandes spéciales
                if user_input.lower() in ['quitter', 'exit', 'quit', 'q']:
                    self._shutdown()
                    break
                
                elif user_input.lower() in ['aide', 'help', '?']:
                    self._show_help()
                    continue
                
                elif user_input.lower() in ['effacer', 'clear', 'reset']:
                    self.claude_client.clear_history()
                    print(f"{Fore.YELLOW}🗑️  Historique effacé\n")
                    continue
                
                elif user_input.lower() in ['historique', 'history']:
                    print(f"\n{self.claude_client.get_history_summary()}\n")
                    continue
                
                # Envoyer le message à Claude
                print(f"{Fore.CYAN}Assistant: ", end="", flush=True)
                
                response = self.claude_client.send_message(user_input)
                
                # Afficher la réponse
                print(f"{Fore.CYAN}{response}{Style.RESET_ALL}\n")
                
                # Sauvegarder la conversation
                self.conversation_manager.save_exchange(
                    user_message=user_input,
                    assistant_message=response,
                    related_task_ids=[self.claude_client.last_task_id] if self.claude_client.last_task_id else None
                )
                
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}👋 Interruption détectée")
                self._shutdown()
                break
            
            except Exception as e:
                logger.error(f"Erreur dans la boucle de conversation: {e}")
                print(f"{Fore.RED}❌ Une erreur s'est produite: {e}\n")
    
    def _show_help(self):
        """Affiche l'aide"""
        help_text = f"""
{Fore.CYAN}╔═══════════════════════════════════════════════════════╗
║                    COMMANDES                          ║
╚═══════════════════════════════════════════════════════╝{Style.RESET_ALL}

{Fore.YELLOW}Commandes spéciales:{Style.RESET_ALL}
  aide, help, ?        Affiche cette aide
  quitter, exit, q     Quitte l'assistant
  effacer, clear       Efface l'historique de conversation
  historique, history  Affiche l'historique

{Fore.YELLOW}Exemples d'utilisation:{Style.RESET_ALL}
  "Ajoute une tâche: appeler Marie demain à 10h"
  "Qu'est-ce que j'ai aujourd'hui ?"
  "Montre-moi mes tâches urgentes"
  "Marque la tâche sur Marie comme terminée"
  "Déplace ma réunion à vendredi"
  "Supprime la tâche d'achat de lait"

{Fore.YELLOW}Astuces:{Style.RESET_ALL}
  • Parle naturellement, l'assistant comprend le français
  • Les dates peuvent être: "demain", "lundi", "dans 3 jours", etc.
  • Tu peux référencer des tâches par leur contenu
  • L'assistant se souvient du contexte de la conversation
"""
        print(help_text)
    
    def _shutdown(self):
        """Arrête proprement l'assistant"""
        if self.is_running:
            print(f"\n{Fore.YELLOW}🛑 Arrêt de l'assistant...")
            
            if self.weaviate_client:
                self.weaviate_client.close()
            
            self.is_running = False
            print(f"{Fore.GREEN}👋 À bientôt !\n")


def main():
    """Point d'entrée principal"""
    assistant = AssistantCLI()
    assistant.start()


if __name__ == "__main__":
    main()

