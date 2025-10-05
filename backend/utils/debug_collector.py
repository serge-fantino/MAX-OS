"""
Collecteur d'informations de debug pour tracer les appels de tools et les logs
"""
import time
import logging
from typing import List, Dict, Any, Optional

# Tarifs Claude API (prix par million de tokens)
# Source: https://www.anthropic.com/pricing
CLAUDE_PRICING = {
    "claude-sonnet-4-20250514": {
        "input": 3.0,    # $3 per 1M tokens
        "output": 15.0   # $15 per 1M tokens
    },
    "claude-3-5-sonnet-20241022": {
        "input": 3.0,
        "output": 15.0
    },
    # Fallback pour d'autres modèles
    "default": {
        "input": 3.0,
        "output": 15.0
    }
}


class DebugCollector:
    """Collecte les logs et les appels de tools pour le debug"""
    
    def __init__(self):
        self.tool_calls: List[Dict[str, Any]] = []
        self.logs: List[Dict[str, Any]] = []
        self.api_exchanges: List[Dict[str, Any]] = []
        self._current_tool_start: Optional[float] = None
    
    def add_log(self, level: str, message: str, data: Any = None):
        """Ajoute un log"""
        self.logs.append({
            'level': level,
            'message': message,
            'data': data,
            'timestamp': time.time() * 1000
        })
    
    def start_tool_call(self, tool_name: str, params: Dict[str, Any]):
        """Marque le début d'un appel de tool"""
        self._current_tool_start = time.time()
        self.add_log('info', f'🔧 Début du tool: {tool_name}', {'params': params})
    
    def end_tool_call(self, tool_name: str, params: Dict[str, Any], result: Dict[str, Any]):
        """Marque la fin d'un appel de tool et enregistre les détails"""
        duration = None
        if self._current_tool_start:
            duration = int((time.time() - self._current_tool_start) * 1000)
            self._current_tool_start = None
        
        success = result.get('success', False)
        
        self.tool_calls.append({
            'tool_name': tool_name,
            'params': params,
            'result': result,
            'success': success,
            'duration': duration,
            'timestamp': time.time() * 1000
        })
        
        if success:
            self.add_log('info', f'✅ Tool {tool_name} réussi', {'duration_ms': duration})
        else:
            self.add_log('error', f'❌ Tool {tool_name} échoué', {
                'error': result.get('error'),
                'duration_ms': duration
            })
    
    def add_api_exchange(self, 
                         system_prompt: str, 
                         messages: List[Dict[str, Any]], 
                         tools: List[Dict[str, Any]], 
                         response: Any,
                         exchange_type: str = "api_call"):
        """Enregistre un échange complet avec l'API Claude"""
        self.api_exchanges.append({
            'type': exchange_type,
            'system_prompt': system_prompt,
            'messages': messages,
            'tools': tools,
            'response': self._serialize_response(response),
            'timestamp': time.time() * 1000
        })
    
    def _calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """
        Calcule le coût en dollars d'un appel API
        
        Args:
            model: Nom du modèle Claude utilisé
            input_tokens: Nombre de tokens en entrée
            output_tokens: Nombre de tokens en sortie
        
        Returns:
            Coût en dollars
        """
        # Récupérer les tarifs pour ce modèle
        pricing = CLAUDE_PRICING.get(model, CLAUDE_PRICING["default"])
        
        # Calculer le coût (prix par million de tokens)
        input_cost = (input_tokens / 1_000_000) * pricing["input"]
        output_cost = (output_tokens / 1_000_000) * pricing["output"]
        
        return input_cost + output_cost
    
    def _serialize_response(self, response: Any) -> Dict[str, Any]:
        """Convertit la réponse Claude en dictionnaire sérialisable"""
        try:
            # Extraire les informations principales de la réponse
            model = getattr(response, 'model', None)
            usage = getattr(response, 'usage', None)
            
            result = {
                'id': getattr(response, 'id', None),
                'model': model,
                'stop_reason': getattr(response, 'stop_reason', None),
                'stop_sequence': getattr(response, 'stop_sequence', None),
                'usage': usage.__dict__ if hasattr(usage, '__dict__') else None,
                'content': []
            }
            
            # Calculer le coût si les informations sont disponibles
            if usage and hasattr(usage, 'input_tokens') and hasattr(usage, 'output_tokens'):
                result['cost_usd'] = self._calculate_cost(
                    model or 'default',
                    usage.input_tokens,
                    usage.output_tokens
                )
            
            # Sérialiser le contenu
            if hasattr(response, 'content'):
                for block in response.content:
                    if hasattr(block, 'type'):
                        if block.type == 'text':
                            result['content'].append({
                                'type': 'text',
                                'text': block.text
                            })
                        elif block.type == 'tool_use':
                            result['content'].append({
                                'type': 'tool_use',
                                'id': block.id,
                                'name': block.name,
                                'input': block.input
                            })
            
            return result
        except Exception as e:
            return {'error': f'Erreur de sérialisation: {str(e)}'}
    
    def to_dict(self) -> Dict[str, Any]:
        """Retourne les données collectées sous forme de dictionnaire"""
        return {
            'tool_calls': self.tool_calls,
            'logs': self.logs,
            'api_exchanges': self.api_exchanges
        }
    
    def clear(self):
        """Efface toutes les données collectées"""
        self.tool_calls = []
        self.logs = []
        self.api_exchanges = []
        self._current_tool_start = None


class DebugLogHandler(logging.Handler):
    """Handler logging qui capture les logs vers un DebugCollector"""
    
    def __init__(self, collector: DebugCollector):
        super().__init__()
        self.collector = collector
    
    def emit(self, record: logging.LogRecord):
        """Capture un log et l'envoie au collector"""
        try:
            # Convertir le niveau de log
            level_map = {
                logging.DEBUG: 'debug',
                logging.INFO: 'info',
                logging.WARNING: 'warning',
                logging.ERROR: 'error',
                logging.CRITICAL: 'error'
            }
            level = level_map.get(record.levelno, 'info')
            
            # Formater le message
            message = self.format(record)
            
            # Extraire les données additionnelles si présentes
            data = None
            if hasattr(record, 'data'):
                data = record.data
            
            self.collector.add_log(level, message, data)
        except Exception:
            self.handleError(record)

