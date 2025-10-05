# Architecture Technique - Assistant Conversationnel avec Mémoire

## 1. Vue d'ensemble de l'Architecture

### 1.1 Stack Technique
- **LLM** : Claude Sonnet 4.5 (Anthropic API)
- **Base de données vectorielle** : Weaviate
- **Backend** : Python 3.11+
- **Librairies principales** :
  - `anthropic` : Client API Claude
  - `weaviate-client` : Client Weaviate
  - `python-dateutil` : Parsing de dates
  - `pydantic` : Validation de données

### 1.2 Schéma Général

```
┌─────────────────┐
│   Utilisateur   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│     Interface Conversationnelle         │
│  (CLI / Chat simple)                    │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│        Claude Sonnet 4.5                │
│   (Compréhension & Orchestration)       │
│                                         │
│   ┌─────────────────────────────┐      │
│   │    Function Calling         │      │
│   │    (Tools)                  │      │
│   └─────────────────────────────┘      │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│      Gestionnaire de Tools              │
│   (Python Backend)                      │
│                                         │
│   ├─ create_task()                     │
│   ├─ search_tasks()                    │
│   ├─ update_task()                     │
│   ├─ delete_task()                     │
│   ├─ get_context()                     │
│   └─ save_context()                    │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│          Weaviate                       │
│   (Base de Données Vectorielle)        │
│                                         │
│   ┌─────────────┐  ┌────────────────┐  │
│   │ Collection  │  │  Collection    │  │
│   │   Tasks     │  │  Conversations │  │
│   └─────────────┘  └────────────────┘  │
└─────────────────────────────────────────┘
```

## 2. Composants Détaillés

### 2.1 Interface Conversationnelle

#### 2.1.1 CLI Simple (Version 1)
```python
# Interface en ligne de commande basique
- Boucle d'interaction simple
- Input/Output texte
- Historique de session
```

#### 2.1.2 Évolution possible
- Interface web simple (Streamlit, Gradio)
- API REST pour intégrations futures

### 2.2 Claude Sonnet - Orchestrateur

#### 2.2.1 Rôle
- Comprendre l'intention de l'utilisateur
- Extraire les entités (dates, priorités, contextes)
- Décider quels tools appeler
- Formatter les réponses de manière naturelle

#### 2.2.2 Configuration
```python
{
  "model": "claude-sonnet-4.5",
  "max_tokens": 4096,
  "temperature": 0.7,
  "system_prompt": "Tu es un assistant personnel...",
  "tools": [...]  # Liste des tools disponibles
}
```

### 2.3 Gestionnaire de Tools (Backend Python)

#### 2.3.1 Architecture du Backend
```
backend/
├── main.py                 # Point d'entrée
├── config.py              # Configuration
├── assistant/
│   ├── __init__.py
│   ├── claude_client.py   # Client Claude avec tools
│   └── conversation.py    # Gestion de la conversation
├── tools/
│   ├── __init__.py
│   ├── task_tools.py      # Tools pour les tâches
│   └── context_tools.py   # Tools pour le contexte
├── database/
│   ├── __init__.py
│   ├── weaviate_client.py # Client Weaviate
│   └── schemas.py         # Schémas des collections
└── utils/
    ├── __init__.py
    ├── date_parser.py     # Parsing de dates en français
    └── validators.py      # Validation des données
```

#### 2.3.2 Tools Principaux

##### Tool 1: create_task
```json
{
  "name": "create_task",
  "description": "Crée une nouvelle tâche dans la todo list",
  "input_schema": {
    "type": "object",
    "properties": {
      "title": {
        "type": "string",
        "description": "Titre court de la tâche"
      },
      "description": {
        "type": "string",
        "description": "Description détaillée (optionnel)"
      },
      "due_date": {
        "type": "string",
        "description": "Date d'échéance au format ISO 8601"
      },
      "priority": {
        "type": "string",
        "enum": ["low", "normal", "high", "urgent"],
        "description": "Niveau de priorité"
      },
      "tags": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Tags associés"
      },
      "context": {
        "type": "string",
        "description": "Contexte ou projet associé"
      }
    },
    "required": ["title"]
  }
}
```

##### Tool 2: search_tasks
```json
{
  "name": "search_tasks",
  "description": "Recherche des tâches par recherche sémantique ou filtres",
  "input_schema": {
    "type": "object",
    "properties": {
      "query": {
        "type": "string",
        "description": "Requête en langage naturel pour recherche sémantique"
      },
      "status": {
        "type": "string",
        "enum": ["todo", "in_progress", "done", "all"],
        "description": "Filtrer par statut"
      },
      "date_filter": {
        "type": "object",
        "properties": {
          "start": {"type": "string"},
          "end": {"type": "string"}
        }
      },
      "priority": {
        "type": "string",
        "enum": ["low", "normal", "high", "urgent"]
      },
      "context": {
        "type": "string",
        "description": "Filtrer par contexte/projet"
      },
      "tags": {
        "type": "array",
        "items": {"type": "string"}
      },
      "limit": {
        "type": "integer",
        "description": "Nombre maximum de résultats",
        "default": 10
      }
    },
    "required": []
  }
}
```

##### Tool 3: update_task
```json
{
  "name": "update_task",
  "description": "Met à jour une tâche existante",
  "input_schema": {
    "type": "object",
    "properties": {
      "task_id": {
        "type": "string",
        "description": "ID de la tâche (ou recherche sémantique si non fourni)"
      },
      "search_query": {
        "type": "string",
        "description": "Description de la tâche à modifier si ID inconnu"
      },
      "updates": {
        "type": "object",
        "properties": {
          "title": {"type": "string"},
          "description": {"type": "string"},
          "due_date": {"type": "string"},
          "priority": {"type": "string"},
          "status": {"type": "string"},
          "tags": {"type": "array"}
        }
      }
    },
    "required": ["updates"]
  }
}
```

##### Tool 4: delete_task
```json
{
  "name": "delete_task",
  "description": "Supprime une tâche",
  "input_schema": {
    "type": "object",
    "properties": {
      "task_id": {"type": "string"},
      "search_query": {"type": "string"}
    }
  }
}
```

##### Tool 5: get_conversation_context
```json
{
  "name": "get_conversation_context",
  "description": "Récupère le contexte des conversations récentes",
  "input_schema": {
    "type": "object",
    "properties": {
      "limit": {
        "type": "integer",
        "default": 5
      }
    }
  }
}
```

##### Tool 6: save_conversation
```json
{
  "name": "save_conversation",
  "description": "Sauvegarde un échange important pour mémoire future",
  "input_schema": {
    "type": "object",
    "properties": {
      "summary": {"type": "string"},
      "key_points": {
        "type": "array",
        "items": {"type": "string"}
      }
    },
    "required": ["summary"]
  }
}
```

### 2.4 Weaviate - Base de Données

#### 2.4.1 Configuration Weaviate

##### Option 1 : Weaviate Cloud Services (WCS)
- Hébergé, facile à démarrer
- Gratuit jusqu'à un certain volume

##### Option 2 : Docker Local
```yaml
version: '3.7'
services:
  weaviate:
    image: semitechnologies/weaviate:latest
    ports:
      - "8080:8080"
    environment:
      QUERY_DEFAULTS_LIMIT: 25
      AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED: 'true'
      PERSISTENCE_DATA_PATH: './data'
      DEFAULT_VECTORIZER_MODULE: 'text2vec-openai'
      ENABLE_MODULES: 'text2vec-openai'
      OPENAI_APIKEY: ${OPENAI_API_KEY}
    volumes:
      - ./weaviate-data:/var/lib/weaviate
```

##### Option 3 : Utiliser le vectorizer intégré de Weaviate
- text2vec-transformers (local, pas d'API externe)
- Autonome mais moins performant

#### 2.4.2 Schéma de Collection : Tasks

```python
tasks_schema = {
    "class": "Task",
    "description": "Une tâche de la todo list",
    "vectorizer": "text2vec-openai",  # ou text2vec-transformers
    "properties": [
        {
            "name": "title",
            "dataType": ["text"],
            "description": "Titre de la tâche",
            "indexFilterable": True,
            "indexSearchable": True
        },
        {
            "name": "description",
            "dataType": ["text"],
            "description": "Description détaillée",
            "indexSearchable": True
        },
        {
            "name": "status",
            "dataType": ["text"],
            "description": "Statut: todo, in_progress, done",
            "indexFilterable": True
        },
        {
            "name": "priority",
            "dataType": ["text"],
            "description": "Priorité: low, normal, high, urgent",
            "indexFilterable": True
        },
        {
            "name": "due_date",
            "dataType": ["date"],
            "description": "Date d'échéance",
            "indexFilterable": True,
            "indexRangeFilters": True
        },
        {
            "name": "created_at",
            "dataType": ["date"],
            "description": "Date de création",
            "indexFilterable": True
        },
        {
            "name": "updated_at",
            "dataType": ["date"],
            "description": "Date de dernière modification"
        },
        {
            "name": "tags",
            "dataType": ["text[]"],
            "description": "Tags associés",
            "indexFilterable": True
        },
        {
            "name": "context",
            "dataType": ["text"],
            "description": "Contexte ou projet",
            "indexFilterable": True
        },
        {
            "name": "is_recurring",
            "dataType": ["boolean"],
            "description": "Tâche récurrente"
        },
        {
            "name": "recurrence_rule",
            "dataType": ["text"],
            "description": "Règle de récurrence (format iCal RRULE)"
        }
    ]
}
```

#### 2.4.3 Schéma de Collection : Conversations

```python
conversations_schema = {
    "class": "Conversation",
    "description": "Historique et contexte des conversations",
    "vectorizer": "text2vec-openai",
    "properties": [
        {
            "name": "timestamp",
            "dataType": ["date"],
            "description": "Date et heure de la conversation",
            "indexFilterable": True
        },
        {
            "name": "user_message",
            "dataType": ["text"],
            "description": "Message de l'utilisateur",
            "indexSearchable": True
        },
        {
            "name": "assistant_message",
            "dataType": ["text"],
            "description": "Réponse de l'assistant",
            "indexSearchable": True
        },
        {
            "name": "summary",
            "dataType": ["text"],
            "description": "Résumé de l'échange important",
            "indexSearchable": True
        },
        {
            "name": "key_points",
            "dataType": ["text[]"],
            "description": "Points clés extraits"
        },
        {
            "name": "related_task_ids",
            "dataType": ["text[]"],
            "description": "IDs des tâches liées"
        }
    ]
}
```

#### 2.4.4 Requêtes Weaviate

##### Recherche sémantique de tâches
```python
result = client.query.get(
    "Task",
    ["title", "description", "status", "priority", "due_date", "tags"]
).with_near_text({
    "concepts": ["appeler client"],
    "certainty": 0.7
}).with_where({
    "path": ["status"],
    "operator": "Equal",
    "valueText": "todo"
}).with_limit(5).do()
```

##### Recherche avec filtres temporels
```python
result = client.query.get("Task", properties).with_where({
    "operator": "And",
    "operands": [
        {
            "path": ["due_date"],
            "operator": "GreaterThanEqual",
            "valueDate": "2025-10-04T00:00:00Z"
        },
        {
            "path": ["due_date"],
            "operator": "LessThanEqual",
            "valueDate": "2025-10-11T23:59:59Z"
        }
    ]
}).do()
```

## 3. Flux de Données

### 3.1 Flux de Création de Tâche

```
1. Utilisateur: "Je dois appeler Marie demain à 10h"
   ↓
2. Interface → Claude API avec historique
   ↓
3. Claude analyse:
   - Intention: créer une tâche
   - Entités: titre="appeler Marie", date="demain 10h"
   ↓
4. Claude appelle: create_task(
     title="Appeler Marie",
     due_date="2025-10-05T10:00:00Z"
   )
   ↓
5. Backend Python:
   - Valide les données
   - Appelle Weaviate pour insertion
   ↓
6. Weaviate:
   - Vectorise le texte (titre + description)
   - Stocke l'objet
   - Retourne UUID
   ↓
7. Backend → Claude: {success: true, task_id: "uuid..."}
   ↓
8. Claude génère réponse naturelle
   ↓
9. Interface → Utilisateur: "J'ai ajouté la tâche..."
```

### 3.2 Flux de Recherche

```
1. Utilisateur: "Qu'est-ce que j'ai avec Marie ?"
   ↓
2. Interface → Claude
   ↓
3. Claude analyse:
   - Intention: rechercher des tâches
   - Critères: recherche sémantique "Marie"
   ↓
4. Claude appelle: search_tasks(
     query="Marie",
     status="all"
   )
   ↓
5. Backend → Weaviate: recherche vectorielle
   ↓
6. Weaviate retourne les résultats pertinents
   ↓
7. Backend formatte et retourne à Claude
   ↓
8. Claude formatte en réponse naturelle
   ↓
9. Utilisateur reçoit: "Tu as une tâche : Appeler Marie..."
```

## 4. Gestion de la Mémoire

### 4.1 Mémoire Court Terme (Session)
- Stockée en mémoire Python
- Historique des N derniers messages
- Contexte immédiat pour références ("celle-ci", "demain aussi")

### 4.2 Mémoire Long Terme (Weaviate)
- Collection Conversations pour historique
- Recherche sémantique dans l'historique
- Permet de retrouver des discussions anciennes

### 4.3 Stratégie de Contexte pour Claude
```python
# Construction du contexte pour chaque requête
context = {
    "system": system_prompt,
    "recent_history": last_10_messages,
    "relevant_past": semantic_search_in_conversations(user_query),
    "user_message": current_message
}
```

## 5. Sécurité et Configuration

### 5.1 Variables d'Environnement
```bash
# .env
ANTHROPIC_API_KEY=sk-ant-...
WEAVIATE_URL=http://localhost:8080
WEAVIATE_API_KEY=...  # si WCS
OPENAI_API_KEY=...     # si vectorizer OpenAI
```

### 5.2 Gestion des Erreurs
- Timeout sur les appels API
- Retry logic pour Weaviate
- Validation stricte des entrées
- Logs détaillés

## 6. Performance et Scalabilité

### 6.1 Optimisations
- Cache des embeddings fréquents
- Batch processing pour créations multiples
- Index optimisés dans Weaviate

### 6.2 Limites
- Pas de concurrence multi-utilisateur en v1
- Volume: ~10,000 tâches max pour performances optimales
- Rate limits API Claude à respecter

## 7. Déploiement

### 7.1 Développement
```bash
# Setup
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Weaviate local
docker-compose up -d

# Run
python backend/main.py
```

### 7.2 Production (future)
- Containerisation complète (Docker Compose)
- Weaviate Cloud Services
- Monitoring et logs centralisés

## 8. Tests

### 8.1 Tests Unitaires
- Validation des tools
- Parsing de dates
- Formatage des réponses

### 8.2 Tests d'Intégration
- Flux complets utilisateur
- Interactions Weaviate
- Appels Claude

### 8.3 Tests de Qualité
- Précision de la compréhension
- Pertinence de la recherche sémantique
- Temps de réponse

## 9. Prochaines Étapes d'Implémentation

### Phase 1 : Fondations (Semaine 1)
1. Setup environnement (Weaviate + Python)
2. Client Weaviate + création des schémas
3. Client Claude avec un tool basique
4. CLI simple pour tester

### Phase 2 : Tools Principaux (Semaine 2)
1. Implémentation des 4 tools tâches
2. Parsing de dates en français
3. Tests des tools isolés

### Phase 3 : Intelligence (Semaine 3)
1. Intégration complète Claude + Tools
2. Gestion du contexte conversationnel
3. Recherche sémantique avancée

### Phase 4 : Raffinement (Semaine 4)
1. Gestion d'erreurs robuste
2. Tests utilisateur
3. Documentation
4. Optimisations

