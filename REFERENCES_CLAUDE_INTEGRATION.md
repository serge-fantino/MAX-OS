# 🤖 Intégration Claude - Références Weaviate

## ✅ Ce qui a été fait

### 1. 📝 Enrichissement du SYSTEM_PROMPT
**Fichier** : `backend/assistant/claude_client.py`

Ajout d'une section complète expliquant à Claude :
- ✨ Le système de graphe de connaissances
- �� Structure des données enrichies (exemples JSON)
- 🎨 Comment utiliser les infos enrichies dans les réponses
- 💡 Avantages du système
- 🔗 Workflow de création avec références

**Exemple de ce que Claude voit maintenant** :
```json
{
  "title": "Préparer présentation",
  "project": {              // ✨ Enrichi auto
    "id": "abc-123",
    "name": "Refonte Site Web",
    "status": "active",
    "color": "#3B82F6"
  },
  "persons": [{name: "Alice Dupont", role: "Designer"}],
  "locationRef": {name: "Bureau Paris", city: "Paris"}
}
```

---

### 2. 🛠️ Enrichissement des Tools
**Fichiers** : `backend/tools/task_tools.py`, `backend/tools/event_tools.py`

Mise à jour des descriptions des tools pour expliquer :

#### `create_task` / `create_event`
```
💡 Pour lier à un projet/personne/lieu :
1. Utilise search_projects/search_people/search_locations pour trouver l'ID
2. Crée la tâche/événement avec cet ID
3. Le système créera automatiquement la référence graphe
```

#### `search_tasks` / `search_events`
```
✨ Les résultats sont automatiquement ENRICHIS :
- task.project contient {name, status, color}
- task.persons contient [{name, email, role}]
- task.locationRef contient {name, city, address}

Utilise directement ces infos enrichies dans tes réponses !
```

---

### 3. 📚 Documentation
**Fichier** : `CLAUDE_REFERENCES_GUIDE.md`

Guide complet pour Claude expliquant :
- 🎯 Résumé du changement (IDs → Données enrichies)
- 📝 Comment utiliser les données enrichies
- 🛠️ Exemples pratiques (recherche, création, événements)
- 🎨 Conseils pour des réponses riches
- 🔗 Relations disponibles
- 📊 Workflow complet avec scénario détaillé
- 💡 Règles d'or

---

## 🎨 Impact sur les réponses de Claude

### ❌ AVANT
```
User: "Quelles sont mes tâches ?"
Claude: "Tu as 3 tâches :
- Préparer présentation (projet: abc-123)
- Appeler client (assigné à: def-456)"
```

### ✅ APRÈS
```
User: "Quelles sont mes tâches ?"
Claude: "Tu as 3 tâches :

📋 **Préparer présentation**
   📁 Projet: **Refonte Site Web** (active)
   👤 Avec: **Alice Dupont** (Designer)
   📍 Lieu: **Bureau Paris**

📋 **Appeler client**
   📁 Projet: **App Mobile** (planified)
   📍 Lieu: **Bureau Lyon**"
```

---

## 🔄 Workflow avec références

### Scénario : "Crée une tâche pour le projet Refonte avec Alice"

```
1️⃣ get_current_datetime()
   → "2025-10-04T18:00:00Z"

2️⃣ search_projects(query="Refonte")
   → [{id: "abc-123", name: "Refonte Site Web", status: "active"}]

3️⃣ search_people(query="Alice")
   → [{id: "def-456", name: "Alice Dupont", role: "Designer"}]

4️⃣ create_task(
     title="Préparer maquettes",
     project_id="abc-123",
     person_ids=["def-456"]
   )
   → task_id: "xyz-789"
   → Le système crée automatiquement les références graphe

5️⃣ set_context_tasks(["xyz-789"])
   → Affiche la tâche dans le contexte

6️⃣ Réponse enrichie:
   "✅ J'ai créé la tâche **Préparer maquettes** !
   
   📁 Projet: **Refonte Site Web** (active)
   👤 Assignée à: **Alice Dupont** (Designer)
   �� Créée aujourd'hui à 18h"
```

---

## 💡 Avantages pour Claude

1. **Moins de recherches** : Plus besoin de chercher séparément les noms
2. **Réponses plus riches** : Contexte complet disponible immédiatement
3. **Validation auto** : Les références sont vérifiées par le système
4. **Performance** : 1 seule requête au lieu de N+1
5. **UX améliorée** : L'utilisateur voit des noms, pas des UUIDs

---

## 🎯 Règles d'or pour Claude

1. ✅ **Toujours** utiliser les données enrichies (project.name, persons[].name)
2. ❌ **Jamais** afficher des UUIDs dans les réponses
3. 🎨 **Toujours** ajouter du contexte (status, role, ville)
4. 🔍 **Toujours** chercher par nom avant de créer avec un lien
5. 📋 **Toujours** appeler set_context_tasks après création/recherche

---

## 🧪 Comment tester

### Test 1 : Recherche enrichie
```
User: "Quelles sont mes tâches du projet Refonte ?"
```

**Attendu** : Claude devrait :
1. Chercher le projet "Refonte" pour obtenir l'ID
2. Chercher les tâches avec project_id
3. Afficher les résultats avec les noms enrichis (pas les IDs)

### Test 2 : Création avec lien
```
User: "Crée une tâche pour le projet Refonte avec Alice"
```

**Attendu** : Claude devrait :
1. Chercher le projet "Refonte"
2. Chercher la personne "Alice"
3. Créer la tâche avec les IDs trouvés
4. Afficher une confirmation enrichie avec les noms

### Test 3 : Événement avec participants
```
User: "Crée une réunion demain à 14h avec Alice et Bob au bureau Paris"
```

**Attendu** : Claude devrait :
1. get_current_datetime()
2. Chercher Alice et Bob
3. Chercher le lieu "bureau Paris"
4. Créer l'événement avec tous les liens
5. Afficher une confirmation enrichie

---

## 📦 Fichiers modifiés

1. ✅ `backend/assistant/claude_client.py` - SYSTEM_PROMPT enrichi
2. ✅ `backend/tools/task_tools.py` - Descriptions tools enrichies
3. ✅ `backend/tools/event_tools.py` - Descriptions tools enrichies
4. ✅ `CLAUDE_REFERENCES_GUIDE.md` - Guide complet
5. ✅ `REFERENCES_CLAUDE_INTEGRATION.md` - Ce document

---

## 🚀 Prochaines étapes (optionnel)

### Améliorations possibles :
1. **Filtres avancés** : Permettre à Claude de filtrer directement par référence
   - Exemple : `search_tasks(project_ref="abc-123")` au lieu de `project_id`
2. **Validation proactive** : Claude vérifie si un projet/personne existe avant de créer
3. **Suggestions** : Claude suggère des projets/personnes basés sur le contexte
4. **Conflits** : Détection de conflits de planning enrichie avec noms

---

Le graphe de connaissances est maintenant pleinement intégré ! 🎉
