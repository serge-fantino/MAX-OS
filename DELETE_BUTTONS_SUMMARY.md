# Boutons de Suppression - Résumé

## Modifications effectuées

J'ai ajouté des **boutons de suppression (X rouge)** sur toutes les cartes d'objets, avec le même comportement que les tâches.

### 1. EventsPanel.jsx
✅ Ajout d'un bouton X rouge qui apparaît au survol
✅ Confirmation avant suppression : "Supprimer cet événement ?"
✅ Appel à `DELETE /api/events/{id}`
✅ Rechargement de la semaine après suppression

### 2. ObjectsPanel.jsx
✅ Ajout d'un bouton X rouge qui apparaît au survol
✅ Confirmation contextuelle selon le type :
   - "Supprimer ce projet ?"
   - "Supprimer cette personne ?"
   - "Supprimer ce lieu ?"
✅ Appel aux endpoints appropriés :
   - `DELETE /api/projects/{id}`
   - `DELETE /api/people/{id}`
   - `DELETE /api/locations/{id}`
✅ Rechargement de la liste après suppression

### 3. TaskCard.jsx
✅ Déjà implémenté (pas de modification)

## UX commune

Pour tous les objets, les boutons d'action :
- Apparaissent au **survol** de la carte (hover)
- Sont groupés en haut à droite
- Bouton bleu 🔗 (Link2) : Ajouter au contexte de conversation
- Bouton rouge ❌ (X) : Supprimer l'objet
- Confirmation native JavaScript avant suppression
- Gestion d'erreur avec `alert()` en cas de problème

## Endpoints API requis

Tous ces endpoints existent déjà dans `api_server.py` :
- ✅ `DELETE /api/tasks/{task_id}`
- ✅ `DELETE /api/events/{event_id}`
- ✅ `DELETE /api/projects/{project_id}`
- ✅ `DELETE /api/people/{person_id}`
- ✅ `DELETE /api/locations/{location_id}`

## Test

Pour tester :
1. Survolez n'importe quelle carte (tâche, événement, projet, personne, lieu)
2. Cliquez sur le bouton X rouge
3. Confirmez la suppression
4. L'objet disparaît de la liste
5. Les données sont supprimées de Weaviate

Toutes les cartes ont maintenant un comportement homogène ! 🎉
