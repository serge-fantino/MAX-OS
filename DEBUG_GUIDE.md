# 🐛 Guide du Mode Debug

## Vue d'ensemble

Le mode debug permet de visualiser en temps réel :
- Les appels aux **tools** (create_task, search_tasks, etc.)
- Les **logs** internes de l'agent
- Les paramètres envoyés et résultats reçus
- Les durées d'exécution

## Activation

Dans l'interface web :
1. Cliquer sur le bouton **"Debug"** en haut à droite
2. Le panneau de debug s'ouvre en bas de l'écran
3. Badge rouge indique le nombre d'événements capturés

## Onglets

### 🔧 Tools
Affiche tous les appels de tools avec :
- **Nom du tool** (ex: `create_task`, `search_tasks`)
- **Timestamp** précis
- **Statut** (✓ Succès / ✗ Erreur)
- **Paramètres** au format JSON
- **Résultat** au format JSON
- **Durée** d'exécution en millisecondes

**Exemple** :
```json
{
  "tool_name": "create_task",
  "params": {
    "title": "Appeler Marie",
    "due_date_string": "demain",
    "priority": "high"
  },
  "result": {
    "success": true,
    "task_id": "abc123-...",
    "message": "Tâche créée avec succès"
  },
  "duration": 45
}
```

### 📝 Logs
Timeline complète de l'exécution avec :
- **Niveau** (INFO / ERROR / WARNING / DEBUG)
- **Message** descriptif
- **Timestamp**
- **Données** additionnelles si présentes

**Exemple de timeline** :
```
[10:32:15] [INFO] 📨 Début du traitement du message
[10:32:15] [INFO] Message utilisateur: "Crée une tâche pour demain"
[10:32:15] [INFO] 🤖 Appel de Claude API...
[10:32:16] [INFO] 🔧 Début du tool: get_current_datetime
[10:32:16] [INFO] ✅ Tool get_current_datetime réussi (12ms)
[10:32:16] [INFO] 🔧 Début du tool: create_task
[10:32:16] [INFO] ✅ Tool create_task réussi (45ms)
[10:32:17] [INFO] ✅ Réponse de Claude reçue
[10:32:17] [INFO] 💾 Sauvegarde dans Weaviate...
[10:32:17] [INFO] Conversation sauvegardée
[10:32:17] [INFO] 📋 Récupération des tâches...
[10:32:17] [INFO] 3 tâches récupérées
```

## Fonctionnalités

### 🗑️ Effacer
- Bouton **Trash** : Efface tous les logs et tool calls
- Confirmation demandée

### 💾 Export
- Bouton **Download** : Exporte les données en JSON
- Format : `debug-{onglet}-{timestamp}.json`
- Utile pour partager ou analyser

### 🔄 Auto-refresh
- Les logs s'ajoutent en temps réel
- Auto-scroll vers le bas dans l'onglet Logs
- Badge rouge mis à jour automatiquement

## Architecture Technique

### Backend (`DebugCollector`)

```python
class DebugCollector:
    """Collecte les logs et tool calls"""
    
    def start_tool_call(tool_name, params)
    def end_tool_call(tool_name, params, result)
    def add_log(level, message, data)
    def to_dict() -> dict
```

### Capture des logs Python

Un `DebugLogHandler` capture automatiquement tous les logs Python du module `backend.*` :

```python
logger = logging.getLogger('backend.assistant.claude_client')
logger.info("🔧 Exécution du tool: create_task")
# → Capturé et envoyé au frontend
```

### Injection dans ClaudeClient

Le `ClaudeClient` accepte un `debug_collector` optionnel :

```python
claude = ClaudeClient(
    task_tools, 
    entity_tools, 
    system_tools,
    debug_collector=collector  # Pour debug
)
```

À chaque appel de tool, le collector est notifié :
- `start_tool_call()` : Début de l'exécution
- `end_tool_call()` : Fin + résultat + durée

### API Response

L'endpoint `/api/chat` retourne :

```json
{
  "response": "J'ai créé la tâche...",
  "tasks": [...],
  "tools_used": ["get_current_datetime", "create_task"],
  "saved": true,
  "debug": {
    "tool_calls": [...],
    "logs": [...]
  }
}
```

## Cas d'usage

### 1. Débugger un problème
**Problème** : Une tâche n'est pas créée correctement

**Action** :
1. Activer le mode debug
2. Reproduire le problème
3. Vérifier l'onglet Tools :
   - Le tool a-t-il été appelé ?
   - Quels paramètres ont été envoyés ?
   - Quelle erreur est retournée ?
4. Vérifier l'onglet Logs pour le contexte

### 2. Optimiser les performances
**Objectif** : Comprendre pourquoi une requête est lente

**Action** :
1. Consulter les durées dans l'onglet Tools
2. Identifier le tool le plus lent
3. Optimiser la requête Weaviate ou la logique

### 3. Comprendre le comportement de Claude
**Objectif** : Voir quels tools Claude décide d'appeler

**Action** :
1. Poser une question à l'assistant
2. Consulter l'onglet Tools
3. Analyser la séquence d'appels
4. Ajuster le prompt système si nécessaire

## Tips

💡 **Performance** : Le mode debug n'impacte pas les performances si désactivé

💡 **Logs verbeux** : Pour plus de détails, modifier le niveau de log dans `api_server.py` :
```python
setup_logging(level=logging.DEBUG)  # Au lieu de INFO
```

💡 **Export** : Exporter régulièrement pour garder un historique

💡 **Erreurs** : Les erreurs sont en rouge dans les logs, faciles à repérer

## Troubleshooting

### Aucun tool call n'apparaît
- Vérifier que Claude appelle bien des tools (pas juste du texte)
- Essayer une requête explicite : "Crée une tâche pour demain"

### Logs vides
- Vérifier que le backend est lancé avec `python api_server.py`
- Vérifier la console Python pour des erreurs
- Le niveau de log doit être INFO ou DEBUG

### Panel ne s'ouvre pas
- Actualiser la page
- Vérifier la console JavaScript (F12)
- Vérifier que le frontend est à jour (`npm install`)

