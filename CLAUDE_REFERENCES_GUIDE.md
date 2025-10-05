# 🤖 Guide Claude - Utilisation des Références Weaviate

## 🎯 Résumé pour Claude

Tu as maintenant accès à un **graphe de connaissances** qui enrichit automatiquement les objets avec leurs relations !

---

## ✨ Ce qui change pour toi

### AVANT (IDs uniquement)
```json
{
  "title": "Préparer présentation",
  "project_id": "abc-123",
  "person_ids": ["def-456"]
}
```

**Problème** : Tu devais faire des recherches séparées pour afficher les noms.

---

### MAINTENANT (Données enrichies automatiquement)
```json
{
  "title": "Préparer présentation",
  "project_id": "abc-123",  // Conservé
  "project": {              // ✨ NOUVEAU : Enrichi auto
    "id": "abc-123",
    "name": "Refonte Site Web",
    "status": "active",
    "color": "#3B82F6"
  },
  "persons": [              // ✨ NOUVEAU : Liste enrichie
    {
      "id": "def-456",
      "name": "Alice Dupont",
      "email": "alice@example.com",
      "role": "Designer"
    }
  ],
  "locationRef": {          // ✨ NOUVEAU : Lieu enrichi
    "id": "ghi-789",
    "name": "Bureau Paris",
    "city": "Paris"
  }
}
```

**Avantage** : Toutes les infos sont déjà là ! Plus besoin de recherches séparées.

---

## 📝 Comment utiliser les données enrichies

### ❌ AVANT : Réponses avec IDs
```
User: "Quelles sont mes tâches ?"
Claude: search_tasks()
Claude: "Tu as 3 tâches :
- Préparer présentation (projet: abc-123)
- Appeler client (assigné à: def-456)"
```

### ✅ MAINTENANT : Réponses enrichies
```
User: "Quelles sont mes tâches ?"
Claude: search_tasks()
Claude: "Tu as 3 tâches :
- **Préparer présentation** 
  📁 Projet: **Refonte Site Web** (active)
  👤 Avec: **Alice Dupont** (Designer)
  📍 Lieu: **Bureau Paris**
  
- **Appeler client**
  📁 Projet: **App Mobile** (planified)"
```

---

## 🛠️ Exemples pratiques

### Exemple 1 : Recherche de tâches
```python
# Appel du tool
result = search_tasks(query="présentation")

# Résultat enrichi automatiquement
[
  {
    "title": "Préparer présentation",
    "project": {
      "name": "Refonte Site Web",
      "status": "active"
    },
    "persons": [
      {"name": "Alice", "role": "Designer"}
    ]
  }
]

# Réponse à l'utilisateur
"J'ai trouvé la tâche **Préparer présentation** pour le projet **Refonte Site Web** (active).
Tu travailles dessus avec **Alice** (Designer)."
```

### Exemple 2 : Création avec lien
```python
User: "Crée une tâche pour le projet Refonte"

# 1. Chercher le projet par nom
projects = search_projects(query="Refonte")
project_id = projects[0]["id"]  # abc-123

# 2. Créer la tâche avec le lien
task_id = create_task(
  title="Nouvelle tâche",
  project_id=project_id  # Le système créera automatiquement la référence graphe
)

# 3. Afficher avec les infos enrichies
"✅ Tâche créée pour le projet **Refonte Site Web** !"
```

### Exemple 3 : Événement avec participants
```python
User: "Crée une réunion avec Alice demain à 14h"

# 1. Chercher Alice
people = search_people(query="Alice")
alice_id = people[0]["id"]

# 2. Créer l'événement
event_id = create_event(
  title="Réunion",
  start_date="2025-10-05T14:00:00Z",
  end_date="2025-10-05T15:00:00Z",
  person_ids=[alice_id]
)

# Résultat enrichi automatiquement contient:
# event.participants = [{"name": "Alice Dupont", "email": "alice@...", "role": "Designer"}]

"✅ Réunion créée pour demain 14h avec **Alice Dupont** (Designer)."
```

---

## 🎨 Conseils pour des réponses riches

### 1. Toujours utiliser les noms enrichis
```
❌ "Tâche du projet abc-123"
✅ "Tâche du projet **Refonte Site Web**"
```

### 2. Ajouter le contexte
```
❌ "Assigné à Alice"
✅ "Assigné à **Alice Dupont** (Designer chez Acme Corp)"
```

### 3. Afficher les status
```
❌ "Projet X"
✅ "Projet **Refonte Site Web** (🟢 active)"
```

### 4. Mentionner les lieux
```
❌ "Réunion demain"
✅ "Réunion demain à **Bureau Paris**"
```

---

## 🔗 Relations disponibles

### Pour les Tâches
- `task.project` → {name, status, color, description}
- `task.persons` → [{name, email, role, company}]
- `task.locationRef` → {name, city, address, country}

### Pour les Événements
- `event.project` → {name, status, color}
- `event.participants` → [{name, email, role}]
- `event.locationRef` → {name, city, address}

---

## 📊 Workflow complet

### Scénario : "Crée une tâche pour le projet Refonte avec Alice"

```
1. get_current_datetime()
   → 2025-10-04T18:00:00Z

2. search_projects(query="Refonte")
   → [{id: "abc-123", name: "Refonte Site Web", status: "active"}]

3. search_people(query="Alice")
   → [{id: "def-456", name: "Alice Dupont", role: "Designer"}]

4. create_task(
     title="Nouvelle tâche",
     project_id="abc-123",
     person_ids=["def-456"]
   )
   → task_id: "xyz-789"

5. set_context_tasks(["xyz-789"])

6. Réponse enrichie:
   "✅ J'ai créé la tâche **Nouvelle tâche** !
   
   📁 Projet: **Refonte Site Web** (active)
   👤 Assignée à: **Alice Dupont** (Designer)
   📅 Créée aujourd'hui à 18h"
```

---

## 🎉 Avantages pour toi (Claude)

1. **Moins de recherches** : Plus besoin de chercher séparément les noms
2. **Réponses plus riches** : Contexte complet disponible immédiatement
3. **Validation auto** : Les références sont vérifiées par le système
4. **Performance** : 1 seule requête au lieu de N+1
5. **UX améliorée** : L'utilisateur voit des noms, pas des UUIDs

---

## 💡 Règles d'or

1. **Toujours** utiliser les données enrichies (project.name, persons[].name, etc.)
2. **Jamais** afficher des UUIDs dans les réponses
3. **Toujours** ajouter du contexte (status, role, ville)
4. **Toujours** chercher par nom avant de créer avec un lien
5. **Toujours** appeler set_context_tasks après création/recherche

---

Le graphe de connaissances travaille pour toi ! 🚀
