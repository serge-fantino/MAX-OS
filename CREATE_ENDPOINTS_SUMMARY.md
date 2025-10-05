# Création d'objets - Modifications complètes

## 🎯 Résumé

Les modifications ont été faites pour permettre la création d'objets directement depuis l'UI :

1. ✅ **ObjectsPanel.jsx** - Ajout du bouton "Créer" et gestion de la suppression
2. ⏳ **ObjectDetailPanel.jsx** - Support du mode création (à modifier)
3. ⏳ **api_server.py** - Ajout des endpoints POST (à ajouter)

## 📋 Modifications à faire

### 1. Ajouter les endpoints POST dans `api_server.py`

**Ajouter après la ligne 375 (juste avant `@app.patch("/api/projects/{project_id}")`):**

```python
@app.post("/api/projects")
async def create_project(name: str, description: Optional[str] = None, status: str = "active"):
    """Crée un nouveau projet"""
    try:
        project_id = weaviate_client.create_project(
            name=name,
            description=description,
            status=status
        )
        project = weaviate_client.get_project_by_id(project_id)
        return project
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


```

**Ajouter après la ligne 420 (juste avant `@app.patch("/api/people/{person_id}")`):**

```python
@app.post("/api/people")
async def create_person(name: str, email: Optional[str] = None, phone: Optional[str] = None, 
                       role: Optional[str] = None, company: Optional[str] = None):
    """Crée une nouvelle personne"""
    try:
        person_id = weaviate_client.create_person(
            name=name,
            email=email,
            phone=phone,
            role=role,
            company=company
        )
        person = weaviate_client.get_person_by_id(person_id)
        return person
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


```

**Ajouter après la ligne 465 (juste avant `@app.patch("/api/locations/{location_id}")`):**

```python
@app.post("/api/locations")
async def create_location(name: str, address: Optional[str] = None, city: Optional[str] = None,
                         country: Optional[str] = None, is_favorite: bool = False):
    """Crée un nouveau lieu"""
    try:
        location_id = weaviate_client.create_location(
            name=name,
            address=address,
            city=city,
            country=country,
            is_favorite=is_favorite
        )
        location = weaviate_client.get_location_by_id(location_id)
        return location
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


```

### 2. Modifier `ObjectDetailPanel.jsx`

Comme le fichier est très long (700+ lignes), voici les modifications à faire manuellement :

#### A) Au début du composant (ligne ~5), ajouter :

```javascript
export default function ObjectDetailPanel({ isOpen, onClose, objectType, objectId, onSave }) {
  // ... états existants ...
  
  // ✅ AJOUTER: Détecter le mode création
  const isCreating = objectId === null
```

#### B) Modifier le useEffect (ligne ~17-22) :

```javascript
useEffect(() => {
  if (isOpen && objectType) {
    if (objectId) {
      // Mode édition : charger l'objet existant
      loadObject()
    } else {
      // Mode création : initialiser un objet vide
      setObject({})
      setEditedData({})
      setIsLoading(false)
    }
    loadReferenceLists()
  }
}, [isOpen, objectId, objectType])
```

#### C) Modifier handleSave (ligne ~92-155), remplacer par :

```javascript
const handleSave = async () => {
  const dataToSend = isCreating ? editedData : { ...editedData }
  
  if (Object.keys(dataToSend).length === 0 && !isCreating) {
    onClose()
    return
  }

  setIsSaving(true)
  try {
    const backendData = { ...dataToSend }
    
    // Mapping des références (code existant)
    if (objectType === 'task') {
      if ('project' in backendData) {
        backendData.project_id = backendData.project
        delete backendData.project
      }
      if ('persons' in backendData) {
        backendData.person_ids = backendData.persons
        delete backendData.persons
      }
      if ('locationRef' in backendData) {
        backendData.location_id = backendData.locationRef
        delete backendData.locationRef
      }
    }
    
    if (objectType === 'event') {
      if ('project' in backendData) {
        backendData.project_id = backendData.project
        delete backendData.project
      }
      if ('participants' in backendData) {
        backendData.person_ids = backendData.participants
        delete backendData.participants
      }
      if ('locationRef' in backendData) {
        backendData.location_id = backendData.locationRef
        delete backendData.locationRef
      }
    }
    
    console.log('Données envoyées:', backendData)
    
    let response
    let endpoint
    
    switch (objectType) {
      case 'task':
        endpoint = isCreating ? '/api/tasks' : `/api/tasks/${objectId}`
        break
      case 'event':
        endpoint = isCreating ? '/api/events' : `/api/events/${objectId}`
        break
      case 'project':
        endpoint = isCreating ? '/api/projects' : `/api/projects/${objectId}`
        break
      case 'person':
        endpoint = isCreating ? '/api/people' : `/api/people/${objectId}`
        break
      case 'location':
        endpoint = isCreating ? '/api/locations' : `/api/locations/${objectId}`
        break
    }
    
    // ✅ NOUVEAU: POST pour créer, PATCH pour modifier
    if (isCreating) {
      response = await axios.post(endpoint, backendData)
    } else {
      response = await axios.patch(endpoint, backendData)
    }
    
    console.log('Réponse:', response.data)
    
    // En mode création, recharger l'objet créé pour avoir les refs enrichies
    if (isCreating) {
      let enrichedObject
      switch (objectType) {
        case 'task':
          enrichedObject = await axios.get(`/api/tasks/${response.data.id}`)
          break
        case 'event':
          enrichedObject = await axios.get(`/api/events/${response.data.id}`)
          break
        case 'project':
          enrichedObject = await axios.get(`/api/projects/${response.data.id}`)
          break
        case 'person':
          enrichedObject = await axios.get(`/api/people/${response.data.id}`)
          break
        case 'location':
          enrichedObject = await axios.get(`/api/locations/${response.data.id}`)
          break
      }
      onSave?.(enrichedObject?.data || response.data)
    } else {
      // Mode édition : comportement existant
      let enrichedObject
      switch (objectType) {
        case 'task':
          enrichedObject = await axios.get(`/api/tasks/${objectId}`)
          break
        case 'event':
          enrichedObject = await axios.get(`/api/events/${objectId}`)
          break
        case 'project':
          enrichedObject = await axios.get(`/api/projects/${objectId}`)
          break
        case 'person':
          enrichedObject = await axios.get(`/api/people/${objectId}`)
          break
        case 'location':
          enrichedObject = await axios.get(`/api/locations/${objectId}`)
          break
      }
      onSave?.(enrichedObject?.data || response.data)
    }
    
    onClose()
  } catch (error) {
    console.error('Erreur sauvegarde:', error)
    alert(`Erreur: ${error.response?.data?.detail || error.message}`)
  } finally {
    setIsSaving(false)
  }
}
```

#### D) Modifier getFields (ligne ~239-327), changer la ligne 240-246 par :

```javascript
const getFields = () => {
  // if (!object) return []  // ❌ Enlever cette ligne
  
  // ✅ En mode création, ne pas afficher les champs en lecture seule
  const commonFields = isCreating ? [] : [
    { key: 'id', label: 'ID', type: 'text', readOnly: true },
    { key: 'created_at', label: 'Créé le', type: 'datetime', readOnly: true },
    { key: 'updated_at', label: 'Modifié le', type: 'datetime', readOnly: true },
  ]

  switch (objectType) {
    // ... rest of the code stays the same ...
  }
}
```

#### E) Modifier le titre (ligne ~650), changer le h2 par :

```javascript
<h2 className="text-xl font-semibold">
  {isCreating ? '➕ Créer' : '✏️ Modifier'} {getTypeLabel()}
</h2>
```

#### F) Ajouter helper getTypeLabel (après getFields, ligne ~328) :

```javascript
const getTypeLabel = () => {
  switch (objectType) {
    case 'task': return 'une tâche'
    case 'event': return 'un événement'
    case 'project': return 'un projet'
    case 'person': return 'un contact'
    case 'location': return 'un lieu'
    default: return 'un objet'
  }
}
```

#### G) Modifier le bouton Enregistrer (ligne ~687), changer par :

```javascript
<button
  onClick={handleSave}
  disabled={isSaving}
  className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-dark disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
>
  {isSaving ? (
    <>
      <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>
      {isCreating ? 'Création...' : 'Enregistrement...'}
    </>
  ) : (
    <>
      <Save className="w-4 h-4" />
      {isCreating ? 'Créer' : 'Enregistrer'}
    </>
  )}
</button>
```

### 3. Rafraîchir la liste dans `App.jsx`

Dans `handleCloseDetail`, ajouter le rafraîchissement :

```javascript
const handleCloseDetail = () => {
  setDetailPanelOpen(false)
  setDetailObjectType(null)
  setDetailObjectId(null)
  // Déclencher un rafraîchissement en passant un timestamp
  setLastUpdate(Date.now())  // Ajouter cet état si nécessaire
}
```

Ou plus simple, dans `ObjectsPanel.jsx`, ajouter un `useEffect` :

```javascript
useEffect(() => {
  // Rafraîchir quand le panel se ferme
  loadObjects()
}, [objectType])
```

## 🧪 Test

1. **Redémarrer le backend**
2. **Aller sur l'onglet "Objects" → "Projets"**
3. **Cliquer sur "Créer"**
4. **Remplir le formulaire** (nom, description, status)
5. **Cliquer sur "Créer"**
6. **Vérifier** que :
   - Le projet est créé
   - La liste se rafraîchit
   - Le panel se ferme

Répéter pour Personnes et Lieux.

## ✅ Résultat attendu

- Bouton "Créer" visible et fonctionnel sur chaque onglet
- Double-clic sur une carte → Mode édition (comportement existant)
- Clic sur "Créer" → Mode création avec formulaire vide
- Création réussie → Objet créé, liste rafraîchie, panel fermé
- Bouton "Créer le premier" visible quand la liste est vide
