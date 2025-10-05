# 🔗 Guide de Migration vers les Références Weaviate

## 📌 Vue d'Ensemble

Ce guide explique comment migrer de **IDs texte** vers **références natives Weaviate** (graphe) de manière **non-destructive**.

### Avant (IDs texte)
```python
{
    "title": "Ma tâche",
    "project_id": "abc-123",  # Simple string
    "person_ids": ["def-456", "ghi-789"]  # Array de strings
}
```

### Après (Références graphe)
```python
{
    "title": "Ma tâche",
    "project_id": "abc-123",  # ✅ Conservé (compatibilité)
    "person_ids": ["def-456", "ghi-789"],  # ✅ Conservé
    "project": "abc-123",  # ✅ NOUVEAU: Référence native
    "persons": ["def-456", "ghi-789"]  # ✅ NOUVEAU: Multi-référence
}
```

---

## 🎯 Objectifs de la Migration

1. **Non-destructive** : Aucune perte de données
2. **Réversible** : Les anciens champs restent fonctionnels
3. **Progressive** : Peut être testée avant déploiement complet
4. **Sécurisée** : Validation automatique des références

---

## 📋 Plan de Migration (3 Étapes)

### Étape 1 : Ajouter les Nouveaux Champs ✅

**Script** : `add_reference_fields.py`

```bash
python add_reference_fields.py
```

**Ce qu'il fait** :
- Ajoute `Task.project` (→ Project)
- Ajoute `Task.persons` (→ Person, multi)
- Ajoute `Task.locationRef` (→ Location)
- Idem pour `Event`
- **Ne touche PAS aux données**
- **Ne supprime PAS les anciens champs**

**Résultat** :
```
Collection Task:
  ├─ project_id (text)       ← Ancien, conservé
  ├─ person_ids (text[])     ← Ancien, conservé
  ├─ location_id (text)      ← Ancien, conservé
  ├─ project (→ Project)     ← NOUVEAU
  ├─ persons (→ Person)      ← NOUVEAU
  └─ locationRef (→ Location)← NOUVEAU
```

---

### Étape 2 : Migrer les Données ✅

**Script** : `migrate_to_references.py`

```bash
python migrate_to_references.py
```

**Ce qu'il fait** :
- Lit toutes les tâches et événements
- Pour chaque objet :
  - Lit `project_id` → Crée référence `project`
  - Lit `person_ids` → Crée références `persons`
  - Lit `location_id` → Crée référence `locationRef`
- Valide que les références existent
- Ignore les références invalides (avec warning)
- Met à jour les objets

**Exemple de log** :
```
🔄 Migration des tâches...
  ✅ Task abc-123: 3 reference(s) added
    ✓ project_id → project ref
    ✓ person_ids → persons refs (2 persons)
    ✓ location_id → locationRef
  ⚠  Task def-456: project xyz-999 not found
  ✅ Task ghi-789: 1 reference(s) added
📊 Tasks: 45 migrated, 3 skipped, 0 errors (total: 48)
```

**Réversible** : Les anciens champs restent intacts, aucune suppression.

---

### Étape 3 : Mettre à Jour le Code

**Fichiers à modifier** :
1. `backend/database/weaviate_client.py`
2. `backend/tools/task_tools.py`
3. `backend/tools/entity_tools.py`
4. `frontend/src/components/ObjectDetailPanel.jsx`

**Exemple de mise à jour** :

#### Avant (création avec ID)
```python
task_id = weaviate_client.create_task(
    title="Ma tâche",
    project_id="abc-123"  # String
)
```

#### Après (création avec référence)
```python
task_id = weaviate_client.create_task(
    title="Ma tâche",
    project_ref="abc-123"  # Converti en référence
)
```

#### Requête avec traversée de graphe
```python
from weaviate.classes.query import QueryReference

task = tasks.query.fetch_object_by_id(
    task_id,
    return_references=[
        QueryReference(
            link_on="project",
            return_properties=["name", "status", "color"]
        ),
        QueryReference(
            link_on="persons",
            return_properties=["name", "email", "role"]
        )
    ]
)

# Résultat enrichi automatiquement !
print(task.references["project"].objects[0].properties["name"])  # "Refonte Site"
print(task.references["persons"][0].properties["name"])  # "Alice"
```

---

## 🔍 Vérification Post-Migration

### Test Manuel dans Weaviate Console

```graphql
{
  Get {
    Task(limit: 1) {
      title
      project_id
      person_ids
      
      # Nouvelles références
      project {
        ... on Project {
          name
          status
        }
      }
      persons {
        ... on Person {
          name
          email
        }
      }
    }
  }
}
```

### Test avec Python

```python
from backend.database.weaviate_client import WeaviateClient
from backend.config import Config

client = WeaviateClient(Config())
tasks = client.client.collections.get("Task")

# Test 1: Vérifier qu'une tâche a des références
task = tasks.query.fetch_object_by_id(
    "votre-task-id",
    return_references=[
        QueryReference(link_on="project"),
        QueryReference(link_on="persons")
    ]
)

print("Project ref:", task.references.get("project"))
print("Persons refs:", task.references.get("persons"))

# Test 2: Filtrer par référence
from weaviate.classes.query import Filter

tasks_of_project = tasks.query.fetch_objects(
    filters=Filter.by_ref("project").by_property("name").equal("Refonte Site"),
    limit=10
)

print(f"Found {len(tasks_of_project.objects)} tasks")
```

---

## 🔧 Utilisation des Références

### 1. Création avec Références

```python
def create_task_with_refs(client, title, project_uuid, person_uuids):
    """Créer une tâche avec des références"""
    tasks = client.collections.get("Task")
    
    task_id = tasks.data.insert(
        properties={
            "title": title,
            "status": "todo",
            "priority": "normal"
        },
        references={
            "project": project_uuid,          # Référence unique
            "persons": person_uuids,          # Multi-référence
            "locationRef": location_uuid      # Référence unique
        }
    )
    
    return task_id
```

### 2. Ajout de Référence Après Création

```python
# Ajouter une personne à une tâche existante
tasks.data.reference_add(
    from_uuid=task_id,
    from_property="persons",
    to=person_id
)
```

### 3. Suppression de Référence

```python
# Retirer une personne d'une tâche
tasks.data.reference_delete(
    from_uuid=task_id,
    from_property="persons",
    to=person_id
)
```

### 4. Remplacement Complet

```python
# Remplacer toutes les personnes
tasks.data.update(
    uuid=task_id,
    properties={"status": "in_progress"},
    references={
        "persons": [new_person1_id, new_person2_id]  # Remplace complètement
    }
)
```

### 5. Requête avec Enrichissement

```python
def get_task_full(task_id):
    """Récupère une tâche avec toutes ses relations enrichies"""
    tasks = client.collections.get("Task")
    
    result = tasks.query.fetch_object_by_id(
        task_id,
        return_references=[
            QueryReference(
                link_on="project",
                return_properties=["name", "description", "status", "color"]
            ),
            QueryReference(
                link_on="persons",
                return_properties=["name", "email", "role", "company"]
            ),
            QueryReference(
                link_on="locationRef",
                return_properties=["name", "address", "city"]
            )
        ]
    )
    
    # Structurer le résultat
    return {
        "id": str(result.uuid),
        "title": result.properties["title"],
        "status": result.properties["status"],
        
        # Projet enrichi
        "project": {
            "id": str(result.references["project"].objects[0].uuid),
            "name": result.references["project"].objects[0].properties["name"],
            "color": result.references["project"].objects[0].properties["color"],
        } if result.references.get("project") else None,
        
        # Personnes enrichies
        "persons": [
            {
                "id": str(p.uuid),
                "name": p.properties["name"],
                "email": p.properties["email"],
            }
            for p in result.references.get("persons", {}).objects
        ],
        
        # Lieu enrichi
        "location": {
            "id": str(result.references["locationRef"].objects[0].uuid),
            "name": result.references["locationRef"].objects[0].properties["name"],
        } if result.references.get("locationRef") else None
    }
```

---

## 🎨 Mise à Jour du Frontend

### ObjectDetailPanel avec Sélecteurs

```jsx
// Avant: Input texte pour project_id
<input 
  type="text" 
  value={project_id} 
  placeholder="ID du projet"
/>

// Après: Dropdown avec liste des projets
<select 
  value={projectId}
  onChange={(e) => handleChange('project', e.target.value)}
>
  <option value="">-- Sélectionner un projet --</option>
  {projects.map(p => (
    <option key={p.id} value={p.id}>
      {p.name} ({p.status})
    </option>
  ))}
</select>
```

### Affichage Enrichi

```jsx
// Avant: Affiche l'ID
<div>Projet: {task.project_id}</div>

// Après: Affiche le nom avec badge coloré
<div>
  Projet: 
  <Badge color={task.project?.color}>
    {task.project?.name || "Aucun"}
  </Badge>
</div>
```

---

## 🚨 Rollback (si nécessaire)

Si la migration pose problème, **rollback facile** :

### Option 1 : Ne Rien Faire
Les anciens champs (`project_id`, etc.) fonctionnent toujours !

### Option 2 : Supprimer les Références
```python
# Script rollback_references.py
tasks = client.collections.get("Task")
all_tasks = tasks.query.fetch_objects(limit=10000)

for task in all_tasks.objects:
    tasks.data.update(
        uuid=task.uuid,
        references={
            "project": None,
            "persons": [],
            "locationRef": None
        }
    )
```

### Option 3 : Supprimer les Propriétés de Référence
```python
# Nécessite reset_collections.py pour retirer les champs du schéma
# ⚠️ Destructif : à faire seulement si besoin
```

---

## 📊 Avantages Après Migration

| Fonctionnalité | Avant | Après |
|----------------|-------|-------|
| Validation | ❌ Aucune | ✅ Automatique |
| Requêtes | 🐌 N+1 queries | ⚡ 1 query enrichie |
| Filtrage | Par ID uniquement | Par propriétés liées |
| UI | Affiche IDs | Affiche noms/détails |
| Graphe | Impossible | ✅ Natif |
| Performance | Lent | Rapide |

---

## 🎉 Résumé

1. **Étape 1** : `python add_reference_fields.py` → Ajoute les champs
2. **Étape 2** : `python migrate_to_references.py` → Migre les données
3. **Étape 3** : Mettre à jour le code progressivement
4. **Optionnel** : Supprimer les anciens champs quand tout fonctionne

**Migration sûre, réversible, et progressive !** 🚀
