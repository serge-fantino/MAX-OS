"""
Utilitaires pour parser les références aux tâches dans les réponses de Claude
"""
import re
from typing import List, Set


def extract_task_ids(text: str) -> List[str]:
    """
    Extrait tous les IDs de tâches du format [TASK:id] depuis un texte
    
    Args:
        text: Texte contenant potentiellement des références de tâches
    
    Returns:
        Liste des IDs de tâches trouvés (sans doublons)
    
    Example:
        >>> extract_task_ids("J'ai créé **Appeler Marie** [TASK:abc-123] pour demain.")
        ['abc-123']
    """
    # Pattern pour capturer [TASK:id]
    pattern = r'\[TASK:([^\]]+)\]'
    matches = re.findall(pattern, text)
    
    # Retourner une liste unique (sans doublons)
    return list(dict.fromkeys(matches))


def highlight_tasks(text: str) -> str:
    """
    Remplace les références [TASK:id] par un format plus visuel
    
    Args:
        text: Texte contenant des références de tâches
    
    Returns:
        Texte avec les références formatées
    """
    # Pour le moment, on garde le format [TASK:id] tel quel
    # Le frontend pourra le rendre différemment
    return text

