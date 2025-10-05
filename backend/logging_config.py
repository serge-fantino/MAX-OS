"""
Configuration du logging pour le backend
"""
import logging
import sys


def setup_logging(level=logging.INFO):
    """
    Configure le système de logging pour le backend
    
    Args:
        level: Niveau de log (DEBUG, INFO, WARNING, ERROR)
    """
    # Créer le logger principal
    logger = logging.getLogger('backend')
    logger.setLevel(level)
    
    # Éviter les doublons si déjà configuré
    if logger.handlers:
        return logger
    
    # Handler pour la console
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    
    # Format des logs
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    
    # Ajouter le handler
    logger.addHandler(console_handler)
    
    # Configurer les loggers des sous-modules
    for module in ['assistant', 'tools', 'database', 'utils']:
        sub_logger = logging.getLogger(f'backend.{module}')
        sub_logger.setLevel(level)
        sub_logger.propagate = True  # Propager au logger parent
    
    return logger

