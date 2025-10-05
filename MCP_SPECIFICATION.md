# Spécification MCP (Model Context Protocol)

## 🎯 Objectif

Implémenter le protocole MCP pour exposer nos outils Weaviate à des LLMs externes (Claude Desktop, etc.) et permettre une intégration tierce avec notre système de gestion de tâches et d'événements.

## 📋 Spécification Fonctionnelle

### 1. **Exposition des Outils**

#### 1.1 Outils de Gestion des Tâches
- `create_task` : Créer une nouvelle tâche
- `search_tasks` : Rechercher des tâches par critères
- `update_task` : Modifier une tâche existante
- `delete_task` : Supprimer une tâche
- `get_task_by_id` : Récupérer une tâche par ID

#### 1.2 Outils de Gestion des Événements
- `create_event` : Créer un nouvel événement
- `search_events` : Rechercher des événements par critères
- `update_event` : Modifier un événement existant
- `delete_event` : Supprimer un événement
- `get_event_by_id` : Récupérer un événement par ID

#### 1.3 Outils de Gestion des Entités
- `create_project` : Créer un nouveau projet
- `search_projects` : Rechercher des projets
- `update_project` : Modifier un projet
- `delete_project` : Supprimer un projet
- `create_person` : Créer une nouvelle personne
- `search_people` : Rechercher des personnes
- `update_person` : Modifier une personne
- `delete_person` : Supprimer une personne
- `create_location` : Créer un nouveau lieu
- `search_locations` : Rechercher des lieux
- `update_location` : Modifier un lieu
- `delete_location` : Supprimer un lieu

#### 1.4 Outils Système
- `get_current_datetime` : Obtenir la date/heure actuelle
- `check_conflicts` : Vérifier les conflits de planning
- `set_context_tasks` : Définir le contexte des tâches affichées

### 2. **Fonctionnalités MCP**

#### 2.1 Serveur MCP
- **Transport** : WebSocket ou HTTP
- **Authentification** : Token-based ou clé API
- **Rate Limiting** : Protection contre les abus
- **Logging** : Traçabilité des appels d'outils

#### 2.2 Gestion des Sessions
- **Contexte persistant** : Maintien du contexte entre les appels
- **Mémoire conversationnelle** : Historique des échanges
- **État des tâches** : Synchronisation avec l'interface web

#### 2.3 Sécurité
- **Validation des entrées** : Sanitisation des paramètres
- **Permissions** : Contrôle d'accès aux outils
- **Audit** : Logs de sécurité

## 🔧 Spécification Technique

### 1. **Architecture MCP**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Claude Desktop│    │   Serveur MCP   │    │   Backend       │
│                 │    │                 │    │   Weaviate      │
│  - Interface    │◄──►│  - Transport    │◄──►│  - Base de      │
│  - LLM          │    │  - Outils       │    │    données      │
│  - Outils       │    │  - Sécurité     │    │  - API REST     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 2. **Implémentation Technique**

#### 2.1 Serveur MCP
```python
# Structure proposée
mcp_server/
├── __init__.py
├── server.py              # Serveur MCP principal
├── tools/                 # Définitions des outils
│   ├── __init__.py
│   ├── task_tools.py      # Outils de tâches
│   ├── event_tools.py     # Outils d'événements
│   ├── entity_tools.py    # Outils d'entités
│   └── system_tools.py    # Outils système
├── transport/             # Transport MCP
│   ├── __init__.py
│   ├── websocket.py       # Transport WebSocket
│   └── http.py           # Transport HTTP
├── security/              # Sécurité
│   ├── __init__.py
│   ├── auth.py           # Authentification
│   └── validation.py     # Validation des entrées
└── config.py             # Configuration
```

#### 2.2 Protocole MCP
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "create_task",
    "arguments": {
      "title": "Nouvelle tâche",
      "description": "Description de la tâche",
      "priority": "high",
      "due_date": "2024-01-15"
    }
  }
}
```

#### 2.3 Réponse MCP
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "success": true,
    "task_id": "abc-123",
    "message": "Tâche créée avec succès"
  }
}
```

### 3. **Configuration MCP**

#### 3.1 Fichier de Configuration Claude Desktop
```json
{
  "mcpServers": {
    "weaviate-assistant": {
      "command": "python",
      "args": ["-m", "mcp_server.server"],
      "env": {
        "WEAVIATE_URL": "https://your-weaviate-instance",
        "WEAVIATE_API_KEY": "your-api-key",
        "MCP_PORT": "8080"
      }
    }
  }
}
```

#### 3.2 Variables d'Environnement
```bash
# Configuration MCP
MCP_PORT=8080
MCP_HOST=localhost
MCP_TRANSPORT=websocket  # ou http

# Sécurité
MCP_AUTH_TOKEN=your-secure-token
MCP_RATE_LIMIT=100  # appels par minute

# Weaviate
WEAVIATE_URL=https://your-weaviate-instance
WEAVIATE_API_KEY=your-api-key

# Logging
MCP_LOG_LEVEL=INFO
MCP_LOG_FILE=mcp_server.log
```

### 4. **Définition des Outils MCP**

#### 4.1 Exemple : create_task
```python
@mcp_tool
def create_task(
    title: str,
    description: str = "",
    priority: str = "normal",
    due_date: str = None,
    project_id: str = None,
    person_ids: List[str] = None,
    location: str = None,
    tags: List[str] = None
) -> dict:
    """
    Créer une nouvelle tâche dans le système.
    
    Args:
        title: Titre de la tâche (requis)
        description: Description détaillée
        priority: Priorité (low, normal, high)
        due_date: Date d'échéance (format ISO)
        project_id: ID du projet associé
        person_ids: Liste des IDs des personnes assignées
        location: Lieu de la tâche
        tags: Liste des tags
    
    Returns:
        dict: Résultat de la création avec l'ID de la tâche
    """
    # Implémentation...
```

#### 4.2 Schéma JSON des Outils
```json
{
  "name": "create_task",
  "description": "Créer une nouvelle tâche dans le système",
  "inputSchema": {
    "type": "object",
    "properties": {
      "title": {
        "type": "string",
        "description": "Titre de la tâche"
      },
      "description": {
        "type": "string",
        "description": "Description détaillée"
      },
      "priority": {
        "type": "string",
        "enum": ["low", "normal", "high"],
        "description": "Priorité de la tâche"
      }
    },
    "required": ["title"]
  }
}
```

## 🚀 Plan d'Implémentation

### Phase 1 : Infrastructure MCP (1-2 semaines)
1. **Setup du serveur MCP**
   - Installation des dépendances MCP
   - Configuration du transport WebSocket/HTTP
   - Authentification basique

2. **Outils de base**
   - Implémentation des outils de tâches
   - Tests unitaires
   - Documentation des APIs

### Phase 2 : Outils Complets (1-2 semaines)
1. **Outils avancés**
   - Outils d'événements
   - Outils d'entités (projets, personnes, lieux)
   - Outils système

2. **Intégration**
   - Tests d'intégration avec Claude Desktop
   - Validation des schémas MCP
   - Gestion des erreurs

### Phase 3 : Production (1 semaine)
1. **Sécurité et Performance**
   - Rate limiting
   - Validation des entrées
   - Logging et monitoring

2. **Documentation**
   - Guide d'installation
   - Guide d'utilisation
   - Exemples d'usage

## 📊 Métriques de Succès

### Fonctionnelles
- ✅ Tous les outils existants exposés via MCP
- ✅ Intégration fonctionnelle avec Claude Desktop
- ✅ Gestion des erreurs robuste
- ✅ Performance acceptable (< 1s par appel)

### Techniques
- ✅ Code coverage > 80%
- ✅ Documentation complète
- ✅ Tests automatisés
- ✅ Monitoring et logs

## 🔍 Cas d'Usage

### 1. **Gestion de Tâches via Claude Desktop**
```
Utilisateur: "Crée une tâche pour préparer la présentation de demain"
Claude Desktop: Appel create_task via MCP
Résultat: Tâche créée dans Weaviate, visible dans l'interface web
```

### 2. **Recherche et Filtrage**
```
Utilisateur: "Montre-moi toutes les tâches urgentes de cette semaine"
Claude Desktop: Appel search_tasks avec filtres
Résultat: Liste des tâches affichée dans Claude Desktop
```

### 3. **Gestion d'Événements**
```
Utilisateur: "Planifie une réunion avec l'équipe pour vendredi"
Claude Desktop: Appel create_event via MCP
Résultat: Événement créé, visible dans le calendrier
```

## 🛡️ Considérations de Sécurité

### 1. **Authentification**
- Token JWT pour l'authentification
- Rotation des tokens
- Validation des permissions

### 2. **Validation des Entrées**
- Sanitisation des paramètres
- Validation des types
- Limitation de la taille des données

### 3. **Rate Limiting**
- Limitation par IP/utilisateur
- Quotas par outil
- Protection contre les abus

### 4. **Audit et Logging**
- Logs de tous les appels d'outils
- Traçabilité des modifications
- Alertes de sécurité

## 📚 Ressources

### Documentation MCP
- [MCP Specification](https://modelcontextprotocol.io/)
- [Claude Desktop MCP](https://docs.anthropic.com/claude/desktop/mcp)

### Outils et Bibliothèques
- [mcp-python](https://github.com/modelcontextprotocol/python-sdk)
- [WebSocket MCP Transport](https://github.com/modelcontextprotocol/websocket-transport)

---

*Cette spécification servira de base pour l'implémentation du serveur MCP et l'intégration avec Claude Desktop.*
