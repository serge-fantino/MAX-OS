"""
Utilitaires pour parser et manipuler les dates en français
"""
from datetime import datetime, timedelta, timezone
from dateutil import parser as date_parser
from typing import Optional
import re


class DateParser:
    """Parser de dates avec support du français"""
    
    # Jours de la semaine en français
    WEEKDAYS_FR = {
        "lundi": 0, "lun": 0,
        "mardi": 1, "mar": 1,
        "mercredi": 2, "mer": 2,
        "jeudi": 3, "jeu": 3,
        "vendredi": 4, "ven": 4,
        "samedi": 5, "sam": 5,
        "dimanche": 6, "dim": 6
    }
    
    @staticmethod
    def parse(date_string: str, reference_date: Optional[datetime] = None) -> Optional[datetime]:
        """
        Parse une date en français ou format ISO
        
        Args:
            date_string: Chaîne représentant une date
            reference_date: Date de référence (par défaut: maintenant)
        
        Returns:
            datetime object ou None si le parsing échoue
        """
        if not date_string:
            return None
        
        if reference_date is None:
            reference_date = datetime.now(timezone.utc)
        
        # S'assurer que reference_date a une timezone
        if reference_date.tzinfo is None:
            reference_date = reference_date.replace(tzinfo=timezone.utc)
        
        date_string = date_string.lower().strip()
        
        # Expressions relatives simples
        if date_string in ["aujourd'hui", "aujourdhui", "auj"]:
            return reference_date.replace(hour=0, minute=0, second=0, microsecond=0)
        
        if date_string in ["demain"]:
            return (reference_date + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        
        if date_string in ["après-demain", "apres-demain", "après demain"]:
            return (reference_date + timedelta(days=2)).replace(hour=0, minute=0, second=0, microsecond=0)
        
        if date_string in ["hier"]:
            return (reference_date - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Jours de la semaine
        for day_name, day_num in DateParser.WEEKDAYS_FR.items():
            if day_name in date_string:
                return DateParser._get_next_weekday(reference_date, day_num)
        
        # Pattern "dans X jours/semaines/mois"
        match = re.search(r'dans (\d+) (jour|jours|semaine|semaines|mois)', date_string)
        if match:
            quantity = int(match.group(1))
            unit = match.group(2)
            
            if unit.startswith('jour'):
                return reference_date + timedelta(days=quantity)
            elif unit.startswith('semaine'):
                return reference_date + timedelta(weeks=quantity)
            elif unit == 'mois':
                # Approximation: 1 mois = 30 jours
                return reference_date + timedelta(days=30 * quantity)
        
        # Pattern "X h" ou "X h Y" pour l'heure
        time_match = re.search(r'(\d{1,2})\s*[h:]\s*(\d{2})?', date_string)
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2)) if time_match.group(2) else 0
            
            # Déterminer si c'est aujourd'hui ou demain
            result_date = reference_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
            # Si l'heure est déjà passée aujourd'hui, on prend demain
            if result_date < reference_date and "demain" not in date_string:
                result_date = result_date + timedelta(days=1)
            elif "demain" in date_string:
                result_date = result_date + timedelta(days=1)
            
            return result_date
        
        # Essayer le parsing standard (ISO, formats classiques)
        try:
            parsed = date_parser.parse(date_string, dayfirst=True)
            # Ajouter timezone UTC si absent
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return parsed
        except:
            pass
        
        return None
    
    @staticmethod
    def _get_next_weekday(reference_date: datetime, target_weekday: int) -> datetime:
        """
        Obtient la prochaine occurrence d'un jour de la semaine
        
        Args:
            reference_date: Date de référence
            target_weekday: Jour cible (0=lundi, 6=dimanche)
        
        Returns:
            datetime du prochain jour de la semaine
        """
        current_weekday = reference_date.weekday()
        days_ahead = target_weekday - current_weekday
        
        # Si c'est le même jour, prendre la semaine prochaine
        if days_ahead <= 0:
            days_ahead += 7
        
        return (reference_date + timedelta(days=days_ahead)).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
    
    @staticmethod
    def format_relative(dt: datetime, reference_date: Optional[datetime] = None) -> str:
        """
        Formate une date de manière relative (ex: "aujourd'hui", "demain", "dans 3 jours")
        
        Args:
            dt: Date à formater
            reference_date: Date de référence (par défaut: maintenant)
        
        Returns:
            Chaîne formatée
        """
        if not dt:
            return ""
        
        if reference_date is None:
            reference_date = datetime.now(timezone.utc)
        
        # S'assurer que les deux dates ont une timezone
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        if reference_date.tzinfo is None:
            reference_date = reference_date.replace(tzinfo=timezone.utc)
        
        # Normaliser les dates pour comparer uniquement les jours
        dt_date = dt.replace(hour=0, minute=0, second=0, microsecond=0)
        ref_date = reference_date.replace(hour=0, minute=0, second=0, microsecond=0)
        
        delta = (dt_date - ref_date).days
        
        # Noms des jours en français
        weekday_names = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
        
        # Format de l'heure si présente
        time_str = ""
        if dt.hour != 0 or dt.minute != 0:
            time_str = f" à {dt.hour:02d}h{dt.minute:02d}"
        
        if delta == 0:
            return f"aujourd'hui{time_str}"
        elif delta == 1:
            return f"demain{time_str}"
        elif delta == -1:
            return f"hier{time_str}"
        elif delta == 2:
            return f"après-demain{time_str}"
        elif 0 < delta < 7:
            return f"{weekday_names[dt.weekday()]}{time_str}"
        elif delta < 0:
            return f"il y a {abs(delta)} jour{'s' if abs(delta) > 1 else ''}"
        else:
            return f"dans {delta} jours{time_str}"
    
    @staticmethod
    def format_datetime(dt: datetime) -> str:
        """
        Formate une date pour affichage
        
        Args:
            dt: Date à formater
        
        Returns:
            Chaîne formatée (ex: "04/10/2025 à 14h30")
        """
        if not dt:
            return ""
        
        if dt.hour == 0 and dt.minute == 0:
            return dt.strftime("%d/%m/%Y")
        else:
            return dt.strftime("%d/%m/%Y à %Hh%M")

