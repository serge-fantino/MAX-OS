# Playground + Fix des Références - Résumé

## 🎮 Nouveau : Tool Playground

J'ai créé un **playground interactif** dans le panneau de debug pour tester les tools directement sans passer par le LLM.

### Composant créé
- **`frontend/src/components/ToolPlayground.jsx`** : Interface de test interactive
- Intégré comme nouvel onglet "🎮 Playground" dans `DebugPanel`

### Fonctionnalités
✅ Sélection d'outil dans un dropdown (update_task, create_task, get_task, etc.)
✅ Éditeur JSON pour les paramètres
✅ Exemples pré-remplis pour chaque outil
✅ Bouton "Exécuter" pour appeler l'API directement
✅ Affichage du résultat avec :
   - Statut (succès/erreur + code HTTP)
   - Durée en ms
   - Réponse formatée JSON
   - Bouton copier

### Utilisation
1. Ouvre le panneau de debug (bouton "🐛 Debug")
2. Va sur l'onglet "🎮 Playground"
3. Sélectionne l'outil à tester
4. Modifie les paramètres JSON
5. Clique sur "Exécuter"
6. Le résultat s'affiche immédiatement

Parfait pour debugger sans avoir à solliciter Claude à chaque fois !

---

## 🔧 Fix : Mise à jour des Références Weaviate

### Problème identifié
Les références cross-collection n'étaient **pas créées lors des mises à jour** de tâches/événements.

**Cause** : Weaviate ne supporte pas le paramètre `references` dans `update()`. Il faut utiliser les méthodes spécialisées `reference_add()` et `reference_delete()`.

### Solution appliquée

#### `update_task()` - `backend/database/weaviate_client.py`

**Nouvelle approche** :
1. ✅ Mettre à jour les **propriétés** (`person_ids`, `project_id`, `location_id`)
2. ✅ Supprimer les **anciennes références** (`reference_delete`)
3. ✅ Ajouter les **nouvelles références** (`reference_add`)

```python
# 1. Update properties (including IDs for compatibility)
tasks.data.update(uuid=task_id, properties=properties)

# 2. Delete old references
tasks.data.reference_delete(from_uuid=task_id, from_property="persons")

# 3. Add new references
for person_id in person_ids:
    tasks.data.reference_add(
        from_uuid=task_id,
        from_property="persons",
        to=person_id
    )
```

#### `update_event()` - Même logique
Même correction appliquée pour les événements avec `participants`, `project`, `locationRef`.

### Résultat

Maintenant quand Claude met à jour une tâche avec `person_ids`:
- ✅ `person_ids` est mis à jour dans les propriétés
- ✅ Les références `persons` sont créées dans le graphe Weaviate
- ✅ `get_task_by_id()` retourne les données **enrichies** avec les objets complets

---

## 🧪 Test avec le Playground

### Exemple de test

1. Ouvre le playground
2. Sélectionne "Update Task"
3. Entre:
```json
{
  "task_id": "6aeef91c-8f79-493c-b900-a6b08402f882",
  "updates": {
    "person_ids": ["9d7ae48d-14e0-43f0-99a8-e553790a3780"]
  }
}
```
4. Exécute
5. Le résultat devrait montrer `person_ids: ["9d7ae48d-..."]` dans la réponse

6. Recharge la tâche avec "Get Task":
```json
{
  "task_id": "6aeef91c-8f79-493c-b900-a6b08402f882"
}
```
7. La réponse devrait contenir `persons: [{name: "...", email: "...", role: "..."}]` enrichi !

---

## 📝 Logs backend améliorés

Les logs montrent maintenant chaque étape :
```
🔄 Mise à jour tâche xxx avec: {person_ids: [...]}
  📝 Propriétés à mettre à jour: {person_ids: [...], updated_at: ...}
  ✅ Références personnes ajoutées: [...]
✅ Tâche mise à jour avec succès
  📊 Tâche après mise à jour: persons=[{name: "..."}]
```

---

## 🎯 Fichiers modifiés

### Frontend
- ✅ `frontend/src/components/ToolPlayground.jsx` (nouveau)
- ✅ `frontend/src/components/DebugPanel.jsx` (intégration du playground)

### Backend
- ✅ `backend/database/weaviate_client.py`
  - `update_task()` : utilise `reference_add/delete`
  - `update_event()` : utilise `reference_add/delete`

---

**Redémarre ton serveur backend** et teste avec le nouveau playground ! 🚀
