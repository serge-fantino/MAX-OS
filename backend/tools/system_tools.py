"""
Tools système pour fournir des informations contextuelles à Claude
"""
from typing import Dict, Any, List
from datetime import datetime, timezone
import locale

# Configurer le locale en français si possible
try:
    locale.setlocale(locale.LC_TIME, 'fr_FR.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_TIME, 'fr_FR')
    except:
        pass  # Garder le locale par défaut


class SystemTools:
    """Tools système pour informations contextuelles"""
    
    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        """
        Retourne les définitions des tools système
        
        Returns:
            Liste des définitions de tools au format Anthropic
        """
        return [
            {
                "name": "get_current_datetime",
                "description": (
                    "Obtient la date et l'heure actuelles précises. "
                    "UTILISE TOUJOURS CE TOOL avant de créer des tâches avec des dates relatives "
                    "(aujourd'hui, demain, cette semaine) ou pour vérifier les tâches en retard. "
                    "C'est la SEULE source fiable de date/heure."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        ]
    
    @staticmethod
    def execute_tool(tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute un tool système
        
        Args:
            tool_name: Nom du tool à exécuter
            tool_input: Paramètres du tool (vide pour get_current_datetime)
        
        Returns:
            Résultat de l'exécution
        """
        if tool_name == "get_current_datetime":
            return SystemTools._get_current_datetime()
        else:
            return {
                "success": False,
                "error": f"Tool système inconnu: {tool_name}"
            }
    
    @staticmethod
    def _get_current_datetime() -> Dict[str, Any]:
        """Retourne la date et l'heure actuelles avec tous les détails"""
        now = datetime.now(timezone.utc)
        now_local = datetime.now()
        
        # Noms des jours en français
        jours = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
        mois = [
            "janvier", "février", "mars", "avril", "mai", "juin",
            "juillet", "août", "septembre", "octobre", "novembre", "décembre"
        ]
        
        jour_semaine = jours[now_local.weekday()]
        nom_mois = mois[now_local.month - 1]
        
        # Calculer la semaine de l'année
        semaine = now_local.isocalendar()[1]
        
        return {
            "success": True,
            "datetime": {
                "iso": now.isoformat(),
                "iso_local": now_local.isoformat(),
                "timestamp": now.timestamp(),
                
                # Informations détaillées
                "year": now_local.year,
                "month": now_local.month,
                "day": now_local.day,
                "hour": now_local.hour,
                "minute": now_local.minute,
                "second": now_local.second,
                
                # Informations lisibles en français
                "weekday": jour_semaine,
                "weekday_number": now_local.weekday() + 1,  # 1=lundi, 7=dimanche
                "month_name": nom_mois,
                "week_number": semaine,
                
                # Formats complets
                "date_fr": f"{now_local.day:02d}/{now_local.month:02d}/{now_local.year}",
                "date_long_fr": f"{jour_semaine} {now_local.day} {nom_mois} {now_local.year}",
                "time_fr": f"{now_local.hour:02d}h{now_local.minute:02d}",
                "datetime_fr": f"{jour_semaine} {now_local.day} {nom_mois} {now_local.year} à {now_local.hour:02d}h{now_local.minute:02d}",
                
                # Timezone
                "timezone": "UTC" if now == now_local else "Local",
                "utc_offset_hours": (now_local - now.replace(tzinfo=None)).seconds // 3600
            },
            "message": f"Nous sommes le {jour_semaine} {now_local.day} {nom_mois} {now_local.year}, il est {now_local.hour:02d}h{now_local.minute:02d}"
        }

