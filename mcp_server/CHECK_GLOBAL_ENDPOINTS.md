# Check Global des Endpoints MCP

## 🔍 **Problème Identifié**

**Même problème que pour les créations** : Le backend retourne les objets directement, mais le client MCP s'attend à un format avec `{"success": true, ...}`.

## 📊 **Endpoints à Vérifier**

### **✅ Endpoints de Création (Déjà Corrigés)**
- `POST /api/tasks` → Retourne objet directement
- `POST /api/projects` → Retourne objet directement  
- `POST /api/people` → Retourne objet directement
- `POST /api/locations` → Retourne objet directement
- `POST /api/events` → Retourne objet directement

### **❌ Endpoints de Mise à Jour (À Corriger)**
- `PATCH /api/tasks/{id}` → Retourne objet directement
- `PATCH /api/projects/{id}` → Retourne objet directement
- `PATCH /api/people/{id}` → Retourne objet directement
- `PATCH /api/locations/{id}` → Retourne objet directement
- `PATCH /api/events/{id}` → Retourne objet directement

### **✅ Endpoints de Suppression (Probablement OK)**
- `DELETE /api/tasks/{id}` → Retourne probablement `{"success": true}`
- `DELETE /api/projects/{id}` → Retourne probablement `{"success": true}`
- `DELETE /api/people/{id}` → Retourne probablement `{"success": true}`
- `DELETE /api/locations/{id}` → Retourne probablement `{"success": true}`
- `DELETE /api/events/{id}` → Retourne probablement `{"success": true}`

### **✅ Endpoints de Lecture (Probablement OK)**
- `GET /api/tasks/{id}` → Retourne objet directement (OK pour lecture)
- `GET /api/projects/{id}` → Retourne objet directement (OK pour lecture)
- `GET /api/people/{id}` → Retourne objet directement (OK pour lecture)
- `GET /api/locations/{id}` → Retourne objet directement (OK pour lecture)
- `GET /api/events/{id}` → Retourne objet directement (OK pour lecture)

## 🧪 **Tests de Validation**

### **Test 1 : Update Task**
```bash
curl -X PATCH http://localhost:8000/api/tasks/81f1a29f-797d-4b45-99fa-c38d03b50fc0 \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Update MCP", "status": "completed"}'
```
**Résultat :** ❌ Retourne objet directement (problème)

### **Test 2 : Update Project**
```bash
curl -X PATCH http://localhost:8000/api/projects/0464d3fb-95fd-4e2c-93ba-db87ef01d4f4 \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Update Project", "status": "completed"}'
```
**Résultat :** ❌ Probablement le même problème

### **Test 3 : Delete Task**
```bash
curl -X DELETE http://localhost:8000/api/tasks/81f1a29f-797d-4b45-99fa-c38d03b50fc0
```
**Résultat :** ✅ Probablement OK

## 🔧 **Corrections Nécessaires**

### **Client MCP - Endpoints Update**
Dans `weaviate_client.py`, corriger tous les endpoints `update_*` :

**Avant :**
```python
return response.json()  # Retourne l'objet directement
```

**Après :**
```python
obj = response.json()
return {"success": True, "object": obj}
```

### **Endpoints à Corriger**
1. `update_task()` 
2. `update_project()`
3. `update_person()`
4. `update_location()`
5. `update_event()`

## 📋 **Plan d'Action**

1. **Tester tous les endpoints** pour confirmer le problème
2. **Corriger le client MCP** pour tous les endpoints update
3. **Tester les endpoints delete** pour vérifier s'ils ont le même problème
4. **Redémarrer le serveur MCP** avec les corrections
5. **Valider dans Claude Desktop**

## 🎯 **Résultat Attendu**

Après corrections :
- ✅ Tous les endpoints de création fonctionnent
- ✅ Tous les endpoints de mise à jour fonctionnent  
- ✅ Tous les endpoints de suppression fonctionnent
- ✅ Tous les 25 outils MCP opérationnels sans erreur
