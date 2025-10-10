# 🚀 Guide d'Utilisation du Serveur MCP

## 📋 **Qu'est-ce que le Serveur MCP ?**

Le **Model Context Protocol (MCP)** permet à Claude Desktop d'accéder directement aux outils de votre application Weaviate Assistant. C'est un pont entre Claude Desktop et votre base de données intelligente.

## 🎯 **Fonctionnement**

### **✅ Architecture**
```
Claude Desktop ↔ MCP Server ↔ Backend API ↔ Weaviate
```

### **✅ Comportement**
- **Pas de processus permanent** : Le serveur MCP s'active uniquement quand Claude Desktop se connecte
- **Communication stdio** : Utilise les entrées/sorties standard (pas de port réseau)
- **Arrêt automatique** : Se ferme quand Claude Desktop se déconnecte

## 🛠️ **Configuration**

### **1. Vérifier la Configuration**
```bash
# Tester que le serveur MCP est prêt
./run_all.sh mcp start

# Vérifier le statut
./run_all.sh status
```

### **2. Configuration Claude Desktop**
Créez ou modifiez le fichier : `~/.config/claude-desktop/config.json`

```json
{
  "mcpServers": {
    "weaviate-assistant": {
      "command": "/Users/serge.fantino/KMSF/weaviate/mcp_server/venv/bin/python",
      "args": ["/Users/serge.fantino/KMSF/weaviate/mcp_server/start_server.py"],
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

### **3. Redémarrer Claude Desktop**
Après modification de la configuration, redémarrez Claude Desktop.

## 🎮 **Utilisation**

### **✅ Commandes Disponibles**
Une fois connecté, Claude Desktop aura accès à **25 outils** :

#### **📋 Tâches**
- `create_task` - Créer une tâche
- `search_tasks` - Rechercher des tâches
- `get_task` - Obtenir une tâche
- `update_task` - Modifier une tâche
- `delete_task` - Supprimer une tâche

#### **📅 Événements**
- `create_event` - Créer un événement
- `search_events` - Rechercher des événements
- `get_event` - Obtenir un événement
- `update_event` - Modifier un événement
- `delete_event` - Supprimer un événement

#### **🏢 Projets**
- `create_project` - Créer un projet
- `search_projects` - Rechercher des projets
- `get_project` - Obtenir un projet
- `update_project` - Modifier un projet
- `delete_project` - Supprimer un projet

#### **👥 Personnes**
- `create_person` - Créer une personne
- `search_people` - Rechercher des personnes
- `get_person` - Obtenir une personne
- `update_person` - Modifier une personne
- `delete_person` - Supprimer une personne

#### **📍 Lieux**
- `create_location` - Créer un lieu
- `search_locations` - Rechercher des lieux
- `get_location` - Obtenir un lieu
- `update_location` - Modifier un lieu
- `delete_location` - Supprimer un lieu

#### **🔧 Système**
- `get_current_datetime` - Date/heure actuelle
- `check_conflicts` - Vérifier les conflits
- `set_context_tasks` - Définir le contexte
- `get_conversations` - Obtenir les conversations

### **✅ Exemples d'Utilisation**

#### **Créer une Tâche**
```
"Crée une tâche 'Réviser le rapport' avec priorité haute pour demain"
```

#### **Rechercher des Tâches**
```
"Montre-moi toutes les tâches en cours"
```

#### **Créer un Événement**
```
"Planifie une réunion avec l'équipe demain à 14h pour 1h"
```

#### **Gérer les Projets**
```
"Crée un nouveau projet 'Refonte Site Web' et assigne-le à Jean"
```

## 🔍 **Dépannage**

### **❌ Problèmes Courants**

#### **1. Claude Desktop ne se connecte pas**
```bash
# Vérifier la configuration
./run_all.sh mcp start

# Vérifier les logs
./run_all.sh logs mcp
```

#### **2. Erreur de chemin**
- Vérifiez que les chemins dans `config.json` sont absolus
- Assurez-vous que l'environnement virtuel MCP existe

#### **3. Backend non accessible**
```bash
# Vérifier que le backend est démarré
./run_all.sh status

# Démarrer le backend si nécessaire
./run_all.sh backend start
```

#### **4. Permissions**
```bash
# Rendre les scripts exécutables
chmod +x mcp_server/start_server.py
chmod +x test_mcp_server.py
```

### **✅ Vérifications**

#### **1. Test de Configuration**
```bash
# Test complet
python test_mcp_server.py
```

#### **2. Test de Connexion**
```bash
# Vérifier que le backend répond
curl http://localhost:8000/docs
```

#### **3. Logs Détaillés**
```bash
# Voir les logs MCP
./run_all.sh logs mcp

# Voir tous les logs
./run_all.sh logs
```

## 🎉 **Avantages**

### **✅ Intégration Native**
- **Claude Desktop** : Interface familière
- **Outils intégrés** : Accès direct aux 25 outils
- **Contexte partagé** : Même base de données

### **✅ Productivité**
- **Commandes naturelles** : "Crée une tâche pour demain"
- **Recherche intelligente** : "Montre-moi les tâches urgentes"
- **Gestion complète** : CRUD sur tous les objets

### **✅ Flexibilité**
- **Multi-plateforme** : Fonctionne sur macOS, Linux, Windows
- **Configuration simple** : Un seul fichier JSON
- **Maintenance facile** : Scripts automatisés

## 🚀 **Résumé**

**Avec le serveur MCP, Claude Desktop devient votre interface privilégiée pour gérer votre assistant Weaviate !**

- 🎯 **Configuration simple** : Un fichier JSON
- 🔧 **25 outils disponibles** : Gestion complète
- 🚀 **Intégration native** : Interface familière
- 🛡️ **Robuste** : Gestion d'erreurs et logs

**Parfait pour une utilisation professionnelle et quotidienne !** 🎉
