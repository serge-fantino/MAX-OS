# Test avec Claude Desktop

## 🚀 Démarrage Rapide

### 1. **Démarrer le Backend Weaviate**
```bash
# Dans le terminal principal
cd /Users/serge.fantino/KMSF/weaviate
python -m backend.main
```

### 2. **Démarrer le Serveur MCP**
```bash
# Dans un nouveau terminal
cd /Users/serge.fantino/KMSF/weaviate/mcp_server
source venv/bin/activate
python main.py
```

### 3. **Configurer Claude Desktop**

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

### 4. **Redémarrer Claude Desktop**

Fermer et rouvrir Claude Desktop pour charger la nouvelle configuration.

## 🧪 Tests à Effectuer

### Test 1 : Vérification de la Connexion
```
Dis-moi quels outils MCP tu as disponibles
```

**Résultat attendu :** Claude devrait lister les 5 outils de tâches disponibles.

### Test 2 : Recherche de Tâches
```
Montre-moi toutes mes tâches
```

**Résultat attendu :** Claude devrait utiliser l'outil `search_tasks` et afficher la liste des tâches.

### Test 3 : Création de Tâche
```
Crée une tâche "Tester MCP" avec priorité haute
```

**Résultat attendu :** Claude devrait utiliser l'outil `create_task` et confirmer la création.

### Test 4 : Recherche avec Filtres
```
Montre-moi toutes les tâches urgentes
```

**Résultat attendu :** Claude devrait utiliser `search_tasks` avec le filtre `priority=high`.

### Test 5 : Modification de Tâche
```
Marque la tâche "Tester MCP" comme terminée
```

**Résultat attendu :** Claude devrait utiliser `update_task` pour changer le statut.

## 🔍 Vérification

### Vérifier les Logs MCP
```bash
# Dans le terminal du serveur MCP
tail -f mcp_server.log
```

### Vérifier dans l'Interface Web
1. Ouvrir http://localhost:3000
2. Vérifier que les tâches créées/modifiées apparaissent
3. Tester la synchronisation bidirectionnelle

## 🐛 Dépannage

### Problème : Claude ne voit pas les outils MCP
**Solution :**
1. Vérifier que le serveur MCP est démarré
2. Vérifier la configuration Claude Desktop
3. Redémarrer Claude Desktop

### Problème : Erreur de connexion
**Solution :**
1. Vérifier que le backend Weaviate est démarré (port 8000)
2. Vérifier les logs MCP pour les erreurs
3. Tester la connexion : `curl http://localhost:8000/health`

### Problème : Outils ne fonctionnent pas
**Solution :**
1. Vérifier les logs MCP
2. Tester manuellement : `python test_mcp.py`
3. Vérifier les variables d'environnement

## 📊 Outils Disponibles

| Outil | Description | Paramètres |
|-------|-------------|------------|
| `create_task` | Créer une tâche | title (requis), description, priority, due_date, etc. |
| `search_tasks` | Rechercher des tâches | query, priority, status, project_id, limit |
| `get_task` | Récupérer une tâche | task_id (requis) |
| `update_task` | Modifier une tâche | task_id (requis), + champs à modifier |
| `delete_task` | Supprimer une tâche | task_id (requis) |

## 🎯 Exemples d'Usage

### Créer une tâche complexe
```
Crée une tâche "Préparer la réunion" avec priorité haute, pour demain, liée au projet Rideval, avec les tags "réunion" et "préparation"
```

### Recherche avancée
```
Montre-moi toutes les tâches du projet Rideval qui sont urgentes et pas encore terminées
```

### Modification multiple
```
Marque toutes les tâches BMW comme terminées et ajoute le tag "livré"
```

## ✅ Validation du Succès

Le test est réussi si :
- [ ] Claude Desktop se connecte au serveur MCP
- [ ] Les 5 outils de tâches sont disponibles
- [ ] Les opérations CRUD fonctionnent
- [ ] Les données sont synchronisées avec l'interface web
- [ ] Les logs MCP montrent les appels d'outils
- [ ] Aucune erreur dans les logs

---

*Une fois ces tests validés, le serveur MCP est prêt pour l'utilisation avec Claude Desktop !*
