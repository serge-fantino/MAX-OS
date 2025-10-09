# 🎮 Playgrounds - Comparaison et Utilisation

## 🎯 **Deux Playgrounds Distincts**

Vous avez maintenant **deux playgrounds** dans la zone de debug, chacun avec un objectif spécifique :

### 1. 🎮 **API Playground** (Onglet "API Playground")
- **Objectif** : Tester directement l'**API REST** du backend
- **Accès** : Endpoints HTTP (`/api/tasks`, `/api/projects`, etc.)
- **Méthodes** : GET, POST, PATCH, DELETE
- **Format** : Appels HTTP directs avec JSON

### 2. 🧠 **LLM Tools Playground** (Onglet "LLM Tools")
- **Objectif** : Simuler les **tools du LLM** (Claude)
- **Accès** : Tools comme `search_tasks`, `create_project`, etc.
- **Méthodes** : Simulation via `/api/chat`
- **Format** : Paramètres de tools avec exemples

---

## 🔍 **Différences Détaillées**

### **API Playground** 🎮
```json
// Exemple : Créer une tâche via API REST
POST /api/tasks
{
  "title": "Nouvelle tâche",
  "status": "todo",
  "priority": "high"
}
```

### **LLM Tools Playground** 🧠
```json
// Exemple : Créer une tâche via tool LLM
Tool: create_task
{
  "title": "Nouvelle tâche",
  "status": "todo", 
  "priority": "high",
  "project_id": "proj-123",
  "person_ids": ["person-456"]
}
```

---

## 🛠️ **Tools Disponibles dans LLM Playground**

### **📋 Tasks (4 tools)**
- `create_task` - Créer une tâche
- `search_tasks` - Rechercher des tâches
- `update_task` - Modifier une tâche
- `delete_task` - Supprimer une tâche

### **📅 Events (4 tools)**
- `create_event` - Créer un événement
- `search_events` - Rechercher des événements
- `update_event` - Modifier un événement
- `delete_event` - Supprimer un événement

### **📁 Projects (4 tools)**
- `create_project` - Créer un projet
- `search_projects` - Rechercher des projets
- `update_project` - Modifier un projet
- `delete_project` - Supprimer un projet

### **👥 People (4 tools)**
- `create_person` - Créer une personne
- `search_people` - Rechercher des personnes
- `update_person` - Modifier une personne
- `delete_person` - Supprimer une personne

### **📍 Locations (4 tools)**
- `create_location` - Créer un lieu
- `search_locations` - Rechercher des lieux
- `update_location` - Modifier un lieu
- `delete_location` - Supprimer un lieu

### **⚙️ System (4 tools)**
- `get_current_datetime` - Date/heure actuelle
- `check_conflicts` - Vérifier conflits
- `set_context_tasks` - Définir contexte
- `get_conversations` - Historique conversations

---

## 🎯 **Quand Utiliser Chaque Playground ?**

### **Utilisez API Playground** 🎮 quand :
- ✅ Vous voulez tester l'API REST directement
- ✅ Vous développez le backend
- ✅ Vous voulez des appels HTTP purs
- ✅ Vous testez les endpoints individuels

### **Utilisez LLM Tools Playground** 🧠 quand :
- ✅ Vous voulez simuler ce que fait Claude
- ✅ Vous testez les tools du LLM
- ✅ Vous voulez voir les paramètres enrichis
- ✅ Vous déboguez les interactions LLM

---

## 🚀 **Fonctionnalités du LLM Tools Playground**

### **Interface Intuitive**
- **Sidebar** : Sélection par catégorie
- **Exemples** : Paramètres pré-remplis
- **Validation** : JSON formaté
- **Résultats** : Affichage structuré

### **Simulation Réaliste**
- **Appel via `/api/chat`** : Comme Claude
- **Paramètres enrichis** : Avec références
- **Gestion d'erreurs** : Affichage des erreurs
- **Timestamp** : Horodatage des résultats

### **Exemples Prêts à l'Emploi**
```json
// search_projects
{
  "query": "projets web",
  "status": "active",
  "limit": 10
}

// create_task avec références
{
  "title": "Réviser le rapport",
  "project_id": "proj-123",
  "person_ids": ["person-456"],
  "location": "Bureau"
}
```

---

## 🎉 **Avantages**

### **Pour les Développeurs**
- 🔧 **Debug facile** : Tester les tools sans Claude
- 📊 **Validation** : Vérifier les paramètres
- 🚀 **Prototypage** : Tester rapidement
- 🐛 **Débogage** : Identifier les problèmes

### **Pour les Utilisateurs**
- 🎯 **Compréhension** : Voir ce que fait Claude
- 📚 **Apprentissage** : Comprendre les tools
- 🔍 **Transparence** : Voir les appels
- ⚡ **Efficacité** : Tester sans conversation

---

## 🎯 **Résumé**

**Vous avez maintenant deux playgrounds complémentaires :**

1. **🎮 API Playground** : Pour tester l'API REST directement
2. **🧠 LLM Tools Playground** : Pour simuler les tools de Claude

**Cela vous donne une visibilité complète sur :**
- ✅ Les appels API directs
- ✅ Les tools du LLM
- ✅ Les paramètres et réponses
- ✅ Le comportement de l'application

**Parfait pour le développement et le débogage !** 🚀
