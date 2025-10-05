# Configuration Claude Desktop - Solution au problème ENOENT

## 🐛 **Problème Identifié**

Claude Desktop ne trouvait pas la commande `python` dans son PATH système, d'où l'erreur `spawn python ENOENT`.

## ✅ **Solutions Disponibles**

### **Solution 1 : Chemin Complet (Recommandée)**

Copier cette configuration dans Claude Desktop :

```bash
cp claude_desktop_config.json ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**Configuration :**
```json
{
  "mcpServers": {
    "weaviate-assistant": {
      "command": "/Users/serge.fantino/KMSF/weaviate/mcp_server/venv/bin/python",
      "args": ["-m", "mcp_server.main"],
      "cwd": "/Users/serge.fantino/KMSF/weaviate",
      "env": {
        "WEAVIATE_URL": "http://localhost:8000",
        "WEAVIATE_API_KEY": "",
        "LOG_LEVEL": "INFO"
      }
    }
  }
}
```

### **Solution 2 : Script Wrapper**

Si la solution 1 ne fonctionne pas, utiliser le script wrapper :

```bash
cp claude_desktop_config_wrapper.json ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**Configuration :**
```json
{
  "mcpServers": {
    "weaviate-assistant": {
      "command": "/Users/serge.fantino/KMSF/weaviate/mcp_server/run_mcp.sh",
      "args": [],
      "env": {
        "WEAVIATE_URL": "http://localhost:8000",
        "WEAVIATE_API_KEY": "",
        "LOG_LEVEL": "INFO"
      }
    }
  }
}
```

## 🚀 **Étapes de Configuration**

### 1. **Vérifier que le serveur MCP fonctionne**
```bash
# Le serveur doit être en cours d'exécution
ps aux | grep "mcp_server.main"
```

### 2. **Copier la configuration**
```bash
# Solution 1 (recommandée)
cp claude_desktop_config.json ~/Library/Application\ Support/Claude/claude_desktop_config.json

# OU Solution 2 (si la 1 ne marche pas)
cp claude_desktop_config_wrapper.json ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

### 3. **Redémarrer Claude Desktop**
- Fermer complètement Claude Desktop
- Rouvrir Claude Desktop
- Vérifier les logs de connexion

### 4. **Tester la connexion**
Dans Claude Desktop :
```
Dis-moi quels outils MCP tu as disponibles
```

## 🔍 **Vérification du Fonctionnement**

### Vérifier les Logs Claude Desktop
Les logs devraient maintenant montrer :
```
[weaviate-assistant] [info] Initializing server...
[weaviate-assistant] [info] Using MCP server command: /Users/serge.fantino/KMSF/weaviate/mcp_server/venv/bin/python
```

**Plus d'erreur `spawn python ENOENT` !**

### Vérifier les Logs MCP
```bash
tail -f /Users/serge.fantino/KMSF/weaviate/mcp_server/mcp_server.log
```

## 🐛 **Dépannage**

### Si le serveur ne démarre pas
```bash
# Tester manuellement
cd /Users/serge.fantino/KMSF/weaviate
/Users/serge.fantino/KMSF/weaviate/mcp_server/venv/bin/python -m mcp_server.main
```

### Si Claude Desktop ne se connecte toujours pas
1. Vérifier que le backend Weaviate est démarré (port 8000)
2. Vérifier les permissions du fichier de configuration
3. Vérifier que le chemin vers Python est correct

### Si les outils ne fonctionnent pas
```bash
# Tester les outils manuellement
cd /Users/serge.fantino/KMSF/weaviate/mcp_server
source venv/bin/activate
python test_mcp.py
```

## ✅ **Validation du Succès**

Le test est réussi si :
- [ ] Plus d'erreur `spawn python ENOENT` dans les logs Claude Desktop
- [ ] Claude Desktop se connecte au serveur MCP
- [ ] Les 5 outils de tâches sont disponibles
- [ ] Les opérations CRUD fonctionnent

---

## 🎯 **Résumé**

**Problème :** Claude Desktop ne trouvait pas `python` dans son PATH
**Solution :** Utiliser le chemin complet vers l'environnement virtuel Python
**Résultat :** Serveur MCP opérationnel avec Claude Desktop

**Le serveur MCP est maintenant prêt pour l'utilisation ! 🚀**
