# Serveur MCP Weaviate

Serveur MCP (Model Context Protocol) simple pour exposer les outils Weaviate à Claude Desktop.

## 🚀 Installation Rapide

### 1. Installer les dépendances

```bash
cd mcp_server
pip install -r requirements.txt
```

### 2. Configuration

Le serveur utilise les mêmes variables d'environnement que le backend :

```bash
export WEAVIATE_URL="http://localhost:8000"
export WEAVIATE_API_KEY=""  # Optionnel pour le test local
export LOG_LEVEL="INFO"
```

### 3. Configuration Claude Desktop

Copier le fichier de configuration dans Claude Desktop :

**macOS:**
```bash
cp claude_desktop_config.json ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**Windows:**
```bash
copy claude_desktop_config.json %APPDATA%\Claude\claude_desktop_config.json
```

**Linux:**
```bash
cp claude_desktop_config.json ~/.config/claude/claude_desktop_config.json
```

### 4. Démarrer le serveur

```bash
python main.py
```

## 🛠️ Outils Disponibles

### Gestion des Tâches

- **`create_task`** - Créer une nouvelle tâche
- **`search_tasks`** - Rechercher des tâches
- **`get_task`** - Récupérer une tâche par ID
- **`update_task`** - Modifier une tâche
- **`delete_task`** - Supprimer une tâche

## 🧪 Test

### 1. Test du serveur

```bash
# Démarrer le serveur
python main.py

# Dans un autre terminal, tester la connexion
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}' | python main.py
```

### 2. Test avec Claude Desktop

1. Ouvrir Claude Desktop
2. Vérifier que le serveur MCP est connecté
3. Tester avec : "Crée une tâche pour tester le système MCP"

## 📝 Exemples d'Usage

### Créer une tâche
```
Crée une tâche "Préparer la présentation" avec priorité haute pour demain
```

### Rechercher des tâches
```
Montre-moi toutes les tâches urgentes
```

### Modifier une tâche
```
Marque la tâche "abc-123" comme terminée
```

## 🔍 Dépannage

### Logs
Les logs sont écrits dans `mcp_server.log` et affichés dans la console.

### Vérifier la configuration
```bash
python -c "from config import MCPConfig; print(MCPConfig().to_dict())"
```

### Tester la connexion backend
```bash
curl http://localhost:8000/health
```

## 📚 Structure

```
mcp_server/
├── main.py              # Point d'entrée
├── server.py            # Serveur MCP principal
├── config.py            # Configuration
├── requirements.txt     # Dépendances
├── tools/
│   ├── weaviate_client.py  # Client pour l'API backend
│   └── task_tools.py       # Outils de gestion des tâches
└── claude_desktop_config.json  # Configuration Claude Desktop
```

## 🚀 Prochaines Étapes

- [ ] Ajouter les outils d'événements
- [ ] Ajouter les outils d'entités (projets, personnes, lieux)
- [ ] Ajouter l'authentification
- [ ] Ajouter les tests automatisés
