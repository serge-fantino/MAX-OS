# 📝 Système d'Édition Générique

## 🎯 Concept

Un **panneau d'édition universel** qui s'adapte automatiquement à tous les types d'objets (Tasks, Events, Projects, People, Locations) basé sur les schémas Weaviate. Double-click sur n'importe quelle carte → affichage et édition complets.

---

## 🎨 Interface : Slide-Over Panel

### Déclenchement
**Double-click** sur n'importe quelle carte :
- TaskCard → Édition de tâche
- EventCard → Édition d'événement
- ObjectCard (projet/personne/lieu) → Édition correspondante

**Apparence** :
```
┌─────────────────────────────────────────────────────┐
│ [Backdrop semi-transparent]                         │
│                                                      │
│                    ┌─────────────────────────────┐  │
│                    │ Header coloré (par type)     │  │
│                    │ 📋 Tâche                     │  │
│                    │ "Préparer la réunion"        │  │
│                    ├─────────────────────────────┤  │
│                    │                              │  │
│                    │ [Tous les champs éditables] │  │
│                    │                              │  │
│                    │ ✓ Titre *                    │  │
│                    │ ✓ Description               │  │
│                    │ ✓ Status [dropdown]          │  │
│                    │ ✓ Priorité [dropdown]        │  │
│                    │ ...                          │  │
│                    │                              │  │
│                    ├─────────────────────────────┤  │
│                    │ 2 champs modifiés            │  │
│                    │ [Annuler] [💾 Enregistrer]   │  │
│                    └─────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

---

## 🏗️ Architecture

### Composant Principal : `ObjectDetailPanel`

**Props** :
```jsx
<ObjectDetailPanel
  isOpen={boolean}           // Ouvert/fermé
  onClose={() => {}}         // Callback fermeture
  objectType={string}        // 'task' | 'event' | 'project' | 'person' | 'location'
  objectId={string}          // UUID de l'objet
  onSave={(object) => {}}    // Callback après sauvegarde
/>
```

**État global dans App.jsx** :
```javascript
const [detailPanelOpen, setDetailPanelOpen] = useState(false)
const [detailObjectType, setDetailObjectType] = useState(null)
const [detailObjectId, setDetailObjectId] = useState(null)
```

---

## 🔄 Flux de Données

### 1. Double-click → Ouverture

```
User: Double-click sur TaskCard
  ↓
onDoubleClick={() => onOpenDetail('task', task.id)}
  ↓
handleOpenDetail(type, id)
  ↓
setDetailObjectType('task')
setDetailObjectId('abc-123')
setDetailPanelOpen(true)
  ↓
ObjectDetailPanel s'affiche en slide-over
```

### 2. Chargement des Données

```
useEffect: isOpen && objectId && objectType
  ↓
loadObject()
  ↓
switch (objectType):
  case 'task': GET /api/tasks/{id}
  case 'event': GET /api/events/{id}
  case 'project': GET /api/projects/{id}
  case 'person': GET /api/people/{id}
  case 'location': GET /api/locations/{id}
  ↓
setObject(response.data)
  ↓
Affichage des champs basé sur getFields()
```

### 3. Édition

```
User: Modifie un champ (ex: titre)
  ↓
handleChange('title', 'Nouveau titre')
  ↓
setEditedData({ ...editedData, title: 'Nouveau titre' })
  ↓
Champ surligné en bleu (border-primary + bg-blue-50)
  ↓
Footer: "1 champ(s) modifié(s)"
```

### 4. Sauvegarde

```
User: Click "💾 Enregistrer"
  ↓
handleSave()
  ↓
switch (objectType):
  case 'task': PATCH /api/tasks/{id} avec editedData
  case 'event': PATCH /api/events/{id} avec editedData
  ...
  ↓
onSave(response.data)
  ↓
App.jsx: Rafraîchit les listes (tasks/events)
  ↓
onClose() → Fermeture du panneau
```

---

## 📋 Schémas de Champs (Basés sur Weaviate)

### Task
```javascript
[
  { key: 'title', label: 'Titre', type: 'text', required: true },
  { key: 'description', label: 'Description', type: 'textarea' },
  { key: 'status', label: 'Status', type: 'select', options: ['todo', 'done'] },
  { key: 'priority', label: 'Priorité', type: 'select', options: ['low', 'normal', 'high', 'urgent'] },
  { key: 'due_date', label: "Date d'échéance", type: 'datetime' },
  { key: 'location', label: 'Lieu', type: 'text' },
  { key: 'project_id', label: 'ID Projet', type: 'text' },
  { key: 'person_ids', label: 'IDs Personnes', type: 'array' },
  { key: 'tags', label: 'Tags', type: 'array' },
  // + champs communs (id, created_at, updated_at)
]
```

### Event
```javascript
[
  { key: 'title', label: 'Titre', type: 'text', required: true },
  { key: 'description', label: 'Description', type: 'textarea' },
  { key: 'event_type', label: 'Type', type: 'select', options: ['meeting', 'rdv', 'conference', 'call', 'formation'] },
  { key: 'start_date', label: 'Date début', type: 'datetime', required: true },
  { key: 'end_date', label: 'Date fin', type: 'datetime', required: true },
  { key: 'duration_minutes', label: 'Durée (min)', type: 'number', readOnly: true },
  { key: 'location', label: 'Lieu', type: 'text' },
  { key: 'project_id', label: 'ID Projet', type: 'text' },
  { key: 'person_ids', label: 'Participants', type: 'array' },
  { key: 'organizer', label: 'Organisateur', type: 'text' },
  { key: 'status', label: 'Status', type: 'select', options: ['confirmed', 'tentative', 'cancelled'] },
  { key: 'notes', label: 'Notes', type: 'textarea' },
  { key: 'tags', label: 'Tags', type: 'array' },
]
```

### Project
```javascript
[
  { key: 'name', label: 'Nom', type: 'text', required: true },
  { key: 'description', label: 'Description', type: 'textarea' },
  { key: 'status', label: 'Status', type: 'select', options: ['active', 'completed', 'archived'] },
  { key: 'start_date', label: 'Date début', type: 'date' },
  { key: 'end_date', label: 'Date fin', type: 'date' },
  { key: 'tags', label: 'Tags', type: 'array' },
]
```

### Person
```javascript
[
  { key: 'name', label: 'Nom', type: 'text', required: true },
  { key: 'email', label: 'Email', type: 'email' },
  { key: 'phone', label: 'Téléphone', type: 'tel' },
  { key: 'role', label: 'Rôle', type: 'text' },
  { key: 'company', label: 'Entreprise', type: 'text' },
  { key: 'notes', label: 'Notes', type: 'textarea' },
  { key: 'tags', label: 'Tags', type: 'array' },
]
```

### Location
```javascript
[
  { key: 'name', label: 'Nom', type: 'text', required: true },
  { key: 'address', label: 'Adresse', type: 'text' },
  { key: 'city', label: 'Ville', type: 'text' },
  { key: 'country', label: 'Pays', type: 'text' },
  { key: 'notes', label: 'Notes', type: 'textarea' },
  { key: 'is_favorite', label: 'Favori', type: 'boolean' },
  { key: 'tags', label: 'Tags', type: 'array' },
]
```

---

## 🎨 Types de Champs Supportés

### text, email, tel
```jsx
<input 
  type="text" 
  value={value}
  onChange={(e) => handleChange(field.key, e.target.value)}
  className={isModified ? 'border-primary bg-blue-50' : ''}
/>
```

### textarea
```jsx
<textarea 
  rows="4"
  value={value}
  onChange={(e) => handleChange(field.key, e.target.value)}
/>
```

### select (dropdown)
```jsx
<select value={value} onChange={...}>
  <option value="">-- Sélectionner --</option>
  {field.options.map(opt => (
    <option key={opt} value={opt}>{opt}</option>
  ))}
</select>
```

### number
```jsx
<input 
  type="number"
  value={value}
  onChange={(e) => handleChange(field.key, parseInt(e.target.value))}
/>
```

### datetime / date
```jsx
<input 
  type="datetime-local"  // ou "date"
  value={new Date(value).toISOString().slice(0, 16)}
  onChange={(e) => handleChange(field.key, new Date(e.target.value).toISOString())}
/>
```

### boolean (checkbox)
```jsx
<input 
  type="checkbox"
  checked={value}
  onChange={(e) => handleChange(field.key, e.target.checked)}
/>
```

### array (tags, person_ids, etc.)
```jsx
// Affichage: "tag1, tag2, tag3"
<input 
  type="text"
  value={Array.isArray(value) ? value.join(', ') : ''}
  onChange={(e) => handleChange(
    field.key, 
    e.target.value.split(',').map(s => s.trim()).filter(Boolean)
  )}
/>
```

### readOnly (id, created_at, updated_at)
```jsx
<div className="bg-gray-50 p-3 rounded">
  <label className="text-xs text-gray-500">{field.label}</label>
  <div className="text-sm text-gray-900">
    {field.type === 'datetime' 
      ? new Date(value).toLocaleString('fr-FR')
      : value || '-'
    }
  </div>
</div>
```

---

## 🎨 Visual Feedback

### Champs Non Modifiés
```
border-gray-300
bg-white
```

### Champs Modifiés
```
border-primary (blue)
bg-blue-50 (surligné en bleu clair)
```

### Header Coloré (par type)
| Type | Couleur | Classe |
|------|---------|--------|
| Task | Bleu | bg-blue-600 |
| Event | Violet | bg-purple-600 |
| Project | Vert | bg-green-600 |
| Person | Orange | bg-orange-600 |
| Location | Bleu | bg-blue-600 |

### Footer
```
Gauche: "2 champ(s) modifié(s)" (si modifications)
Droite: [Annuler] [💾 Enregistrer]
```

---

## 🔧 API Endpoints Utilisés

### Lecture (GET)
```
GET /api/tasks/{id}
GET /api/events/{id}
GET /api/projects/{id}
GET /api/people/{id}
GET /api/locations/{id}
```

### Mise à jour (PATCH)
```
PATCH /api/tasks/{id}
PATCH /api/events/{id}
PATCH /api/projects/{id}
PATCH /api/people/{id}
PATCH /api/locations/{id}

Body: { field1: newValue1, field2: newValue2, ... }
```

---

## 💡 Cas d'Usage

### Scénario 1 : Modifier une Tâche Rapidement
```
1. Double-click sur une TaskCard
2. Panneau s'ouvre avec tous les détails
3. Changer status: todo → done
4. Changer priorité: normal → high
5. Click "Enregistrer"
6. Fermeture automatique + mise à jour de la liste
```

### Scénario 2 : Visualiser un Événement Complet
```
1. Double-click sur un événement dans le calendrier
2. Voir tous les détails:
   - Titre, description, type
   - Dates (début/fin), durée calculée
   - Lieu, participants, organisateur
   - Status, notes, tags
3. Vérifier les infos sans modifier
4. Click backdrop ou × pour fermer
```

### Scénario 3 : Enrichir un Projet
```
1. Onglet "Objets" → Projets
2. Double-click sur un projet
3. Ajouter description détaillée
4. Ajouter tags: web, urgent, client-xyz
5. Mettre start_date et end_date
6. Sauvegarder
7. Projet enrichi disponible pour filtrage
```

### Scénario 4 : Édition Multi-Champs
```
1. Double-click sur une tâche
2. Modifier plusieurs champs:
   - Titre: correction de typo
   - Description: ajout de détails
   - Due date: repousser de 2 jours
   - Ajouter tags
   - Lier à un projet
3. Footer affiche: "5 champ(s) modifié(s)"
4. Enregistrer → Tous les champs mis à jour en 1 seul PATCH
```

---

## 🚀 Avantages du Système Générique

### 1. **DRY (Don't Repeat Yourself)**
- Un seul composant pour tous les types
- Pas besoin de créer 5 éditeurs différents
- Maintenance centralisée

### 2. **Basé sur les Schémas Weaviate**
- Cohérence avec la base de données
- Tous les champs disponibles automatiquement
- Facile d'ajouter de nouveaux champs

### 3. **UX Cohérente**
- Même expérience pour tous les objets
- Apprentissage rapide
- Pas de surprise

### 4. **Performance**
- Chargement à la demande (uniquement si ouvert)
- Sauvegarde optimisée (seulement les champs modifiés)
- Pas de reload de page

### 5. **Extensibilité**
- Nouveau type d'objet ? Ajouter dans le switch
- Nouveau type de champ ? Ajouter dans renderField()
- Pas de refactoring massif

---

## 🔮 Évolutions Possibles

### À Court Terme
- [ ] Validation des champs (email, téléphone, dates)
- [ ] Messages d'erreur inline
- [ ] Raccourcis clavier (Ctrl+S pour sauvegarder, Esc pour fermer)
- [ ] Undo/Redo

### À Moyen Terme
- [ ] Historique des modifications
- [ ] Diff visuel (avant/après)
- [ ] Auto-save (brouillon)
- [ ] Lock optimiste (éviter conflits d'édition concurrente)

### À Long Terme
- [ ] Édition de relations (sélecteur de projet, personnes, etc.)
- [ ] Upload de fichiers/images
- [ ] Champs custom par utilisateur
- [ ] Templates de création

---

## 🎓 Guide Développeur

### Ajouter un Nouveau Type d'Objet

1. **Backend** : Créer les endpoints API
```python
@app.get("/api/newtypes/{id}")
@app.patch("/api/newtypes/{id}")
```

2. **ObjectDetailPanel** : Ajouter dans les switches
```javascript
switch (objectType) {
  case 'newtype':
    response = await axios.get(`/api/newtypes/${objectId}`)
    break
}
```

3. **getFields()** : Définir le schéma
```javascript
case 'newtype':
  return [
    { key: 'name', label: 'Nom', type: 'text', required: true },
    { key: 'description', label: 'Description', type: 'textarea' },
    ...
  ]
```

4. **Carte** : Ajouter double-click
```jsx
<NewTypeCard 
  onDoubleClick={() => onOpenDetail('newtype', obj.id)}
/>
```

### Ajouter un Nouveau Type de Champ

```javascript
// Dans renderField()
case 'newtype':
  return (
    <div key={field.key}>
      <label>{field.label}</label>
      <YourCustomInput
        value={getValue(field.key)}
        onChange={(val) => handleChange(field.key, val)}
      />
    </div>
  )
```

---

## 📊 Métriques

### Performance
- Temps de chargement: < 200ms
- Temps de sauvegarde: < 300ms
- Taille du composant: ~15KB

### Usage
- Nombre d'ouvertures/jour
- Taux de modification vs consultation
- Champs les plus modifiés
- Types d'objets les plus édités

---

## 🐛 Debugging

### Logs de Debug
L'ouverture et la sauvegarde sont loggées :
```javascript
addDebugLog('info', `Ouverture du détail: ${type} ${id}`)
addDebugLog('info', `Objet sauvegardé: ${type} ${savedObject.id}`)
```

### Console Logs
```javascript
console.error('Erreur chargement objet:', error)
console.error('Erreur sauvegarde:', error)
```

### Troubleshooting

**Problème** : Le panneau ne s'ouvre pas
- Vérifier que `onOpenDetail` est passé correctement
- Vérifier que `detailPanelOpen` est true
- Console : erreurs React ?

**Problème** : Les données ne se chargent pas
- Vérifier l'endpoint API (200 OK ?)
- Vérifier le `objectId` (valide ?)
- Console : erreur axios ?

**Problème** : La sauvegarde ne fonctionne pas
- Vérifier que `editedData` n'est pas vide
- Vérifier l'endpoint PATCH
- Vérifier que les champs sont valides

---

## ✨ Résumé

Le système d'édition générique offre :
- 🚀 **Rapidité** : Double-click → édition complète
- 🎯 **Précision** : Tous les champs visibles et modifiables
- 🔄 **Simplicité** : Un seul composant pour tout
- 🎨 **Cohérence** : UX uniforme
- 📦 **Extensible** : Facile d'ajouter des types/champs

Un vrai **game-changer** pour la productivité ! 🎉

