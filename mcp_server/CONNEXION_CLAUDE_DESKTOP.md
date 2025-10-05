# Connexion à Claude Desktop

## ✅ **Serveur MCP en cours d'exécution**

Le serveur MCP est maintenant **démarré et fonctionnel** ! 🎉

## 🔧 **Configuration Claude Desktop**

### 1. **Copier la Configuration**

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

### 2. **Redémarrer Claude Desktop**

- Fermer complètement Claude Desktop
- Rouvrir Claude Desktop
- Le serveur MCP devrait se connecter automatiquement

## 🧪 **Test de Connexion**

### Test 1 : Vérifier la Connexion
Dans Claude Desktop, tapez :
```
Dis-moi quels outils MCP tu as disponibles
```

**Résultat attendu :** Claude devrait lister les 5 outils de tâches.

### Test 2 : Recherche de Tâches
```
Montre-moi toutes mes tâches
```

**Résultat attendu :** Claude devrait utiliser l'outil `search_tasks` et afficher vos tâches.

### Test 3 : Création de Tâche
```
Crée une tâche "Test MCP" avec priorité normale
```

**Résultat attendu :** Claude devrait créer la tâche et confirmer.

## 🔍 **Vérification du Fonctionnement**

### Vérifier les Logs MCP
```bash
# Dans le terminal du serveur MCP
tail -f mcp_server.log
```

### Vérifier dans l'Interface Web
1. Ouvrir http://localhost:3000
2. Vérifier que les nouvelles tâches apparaissent
3. Tester la synchronisation

## 🐛 **Dépannage**

### Problème : Claude ne voit pas les outils
**Solutions :**
1. Vérifier que le serveur MCP est démarré : `ps aux | grep python`
2. Vérifier la configuration : `cat ~/Library/Application\ Support/Claude/claude_desktop_config.json`
3. Redémarrer Claude Desktop

### Problème : Erreur de connexion
**Solutions :**
1. Vérifier que le backend Weaviate est démarré (port 8000)
2. Tester : `curl http://localhost:8000/health`
3. Vérifier les logs MCP

### Problème : Outils ne fonctionnent pas
**Solutions :**
1. Vérifier les logs MCP
2. Tester manuellement : `python test_mcp.py`
3. Vérifier les variables d'environnement

## 📊 **Outils Disponibles**

| Outil | Description | Exemple d'usage |
|-------|-------------|-----------------|
| `create_task` | Créer une tâche | "Crée une tâche 'Appeler Marie' pour demain" |
| `search_tasks` | Rechercher des tâches | "Montre-moi les tâches urgentes" |
| `get_task` | Récupérer une tâche | "Donne-moi les détails de la tâche abc-123" |
| `update_task` | Modifier une tâche | "Marque la tâche abc-123 comme terminée" |
| `delete_task` | Supprimer une tâche | "Supprime la tâche abc-123" |

## 🎯 **Exemples d'Usage Avancés**

### Créer une tâche complexe
```
Crée une tâche "Préparer la réunion" avec priorité haute, pour demain, liée au projet Rideval, avec les tags "réunion" et "préparation"
```

### Recherche avec filtres
```
Montre-moi toutes les tâches du projet Rideval qui sont urgentes et pas encore terminées
```

### Modification multiple
```
Marque toutes les tâches BMW comme terminées et ajoute le tag "livré"
```

## ✅ **Validation du Succès**

Le test est réussi si :
- [ ] Claude Desktop se connecte au serveur MCP
- [ ] Les 5 outils de tâches sont disponibles
- [ ] Les opérations CRUD fonctionnent
- [ ] Les données sont synchronisées avec l'interface web
- [ ] Aucune erreur dans les logs

---

## 🚀 **Le serveur MCP est prêt !**

Votre serveur MCP Weaviate est maintenant **opérationnel** et prêt à être utilisé avec Claude Desktop. 

**Prochaines étapes :**
1. Configurer Claude Desktop (voir ci-dessus)
2. Tester la connexion
3. Utiliser les outils de gestion de tâches
4. Étendre avec d'autres outils si nécessaire

**Bon test ! 🎉**
