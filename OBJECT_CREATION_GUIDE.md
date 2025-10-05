# Guide: Ajout de la création d'objets dans ObjectDetailPanel

## Modifications à faire dans `frontend/src/components/ObjectDetailPanel.jsx`

### 1. Détecter le mode création

Ajouter au début de la fonction :
```javascript
export default function ObjectDetailPanel({ isOpen, onClose, objectType, objectId, onSave }) {
  // ... états existants ...
  
  // ✅ NOUVEAU: Détecter le mode création
  const isCreating = objectId === null
```

### 2. Modifier useEffect pour initialiser en mode création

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
    loadReferenceLists()  // Charger les listes pour les dropdowns
  }
}, [isOpen, objectId, objectType])
```

### 3. Modifier handleSave pour supporter POST (création)

```javascript
const handleSave = async () => {
  // En mode création, toutes les données sont dans editedData
  const dataToSend = isCreating ? editedData : { ...editedData }
  
  if (Object.keys(dataToSend).length === 0 && !isCreating) {
    onClose()
    return
  }

  setIsSaving(true)
  try {
    // Mapper les noms de champs du frontend vers le backend
    const backendData = { ...dataToSend }
    
    // ... mapping existant des références ...
    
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
    
    // ✅ NOUVEAU: Utiliser POST pour créer, PATCH pour modifier
    if (isCreating) {
      response = await axios.post(endpoint, backendData)
    } else {
      response = await axios.patch(endpoint, backendData)
    }
    
    // Le reste est identique...
    onSave?.(response.data)
    onClose()
  } catch (error) {
    console.error('Erreur sauvegarde:', error)
    alert(`Erreur: ${error.response?.data?.detail || error.message}`)
  } finally {
    setIsSaving(false)
  }
}
```

### 4. Modifier getFields() pour filtrer les champs en lecture seule

```javascript
const getFields = () => {
  // En mode création, ne pas afficher les champs en lecture seule
  const commonFields = isCreating ? [] : [
    { key: 'id', label: 'ID', type: 'text', readOnly: true },
    { key: 'created_at', label: 'Créé le', type: 'datetime', readOnly: true },
    { key: 'updated_at', label: 'Modifié le', type: 'datetime', readOnly: true },
  ]

  switch (objectType) {
    case 'task':
      return [
        { key: 'title', label: 'Titre', type: 'text', required: true },
        // ... autres champs ...
        ...commonFields,
      ]
    // ... autres cas ...
  }
}
```

### 5. Modifier le titre du panneau

```javascript
return (
  <div className={...}>
    <div className="flex items-center justify-between p-4 border-b border-gray-200">
      <h2 className="text-xl font-semibold">
        {isCreating ? '➕ Créer' : '✏️ Modifier'} {getTypeLabel()}
      </h2>
      {/* ... */}
    </div>
    {/* ... */}
  </div>
)
```

### 6. Ajouter getTypeLabel() helper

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

### 7. Modifier le bouton Enregistrer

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

## Endpoints API nécessaires

Vérifier que ces endpoints POST existent dans `api_server.py` :

- ✅ `POST /api/projects` → Appelle `entity_tools.create_project()`
- ✅ `POST /api/people` → Appelle `entity_tools.create_person()`
- ✅ `POST /api/locations` → Appelle `entity_tools.create_location()`
- ✅ `POST /api/tasks` → Appelle `task_tools.create_task()`
- ✅ `POST /api/events` → Appelle `event_tools.create_event()`

Si ces endpoints n'existent pas, il faut les ajouter dans `api_server.py`.

## Rafraîchissement de la liste

Dans `App.jsx`, modifier `handleDetailSave` pour rafraîchir `ObjectsPanel` :

```javascript
const handleDetailSave = (updatedObject) => {
  console.log('Objet sauvegardé:', updatedObject)
  // La fenêtre de détail se ferme automatiquement
  // ObjectsPanel se rafraîchira automatiquement via useEffect si on reload
}
```

Dans `ObjectsPanel.jsx`, ajouter un `useEffect` qui écoute les fermetures du panel :

```javascript
useEffect(() => {
  // Rafraîchir la liste quand le panel se ferme
  if (!detailPanelOpen) {
    loadObjects()
  }
}, [detailPanelOpen])
```

## Résultat attendu

✅ Bouton "Créer" dans chaque onglet (Projets, Personnes, Lieux)
✅ Clic sur "Créer" → Ouvre ObjectDetailPanel en mode création
✅ Formulaire vide avec seulement les champs éditables
✅ Clic sur "Créer" → POST vers l'API
✅ Création réussie → Ferme le panel et rafraîchit la liste
✅ Double-clic sur une carte → Ouvre en mode édition (comportement existant)
