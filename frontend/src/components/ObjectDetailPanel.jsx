import { useState, useEffect } from 'react'
import { X, Save, Calendar, User, Folder, MapPin, CheckSquare } from 'lucide-react'
import axios from 'axios'

export default function ObjectDetailPanel({ isOpen, onClose, objectType, objectId, onSave }) {
  const isCreating = objectId === null  // Mode création si objectId est null
  
  const [object, setObject] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [isSaving, setIsSaving] = useState(false)
  const [editedData, setEditedData] = useState({})
  
  // États pour les listes de référence (dropdowns)
  const [projects, setProjects] = useState([])
  const [people, setPeople] = useState([])
  const [locations, setLocations] = useState([])
  const [loadingReferences, setLoadingReferences] = useState(false)

  useEffect(() => {
    if (isOpen && objectType) {
      if (isCreating) {
        // Mode création : initialiser un objet vide
        setObject(getEmptyObject(objectType))
        setEditedData({})
        loadReferenceLists()
      } else if (objectId) {
        // Mode édition : charger l'objet existant
        loadObject()
        loadReferenceLists()
      }
    }
  }, [isOpen, objectId, objectType])

  const getEmptyObject = (type) => {
    // Objet minimal pour chaque type
    const baseObject = {
      id: null,
      created_at: null,
      updated_at: null,
    }

    switch (type) {
      case 'task':
        return { ...baseObject, title: '', description: '', status: 'todo', priority: 'normal' }
      case 'event':
        return { ...baseObject, title: '', description: '', event_type: 'meeting', status: 'confirmed' }
      case 'project':
        return { ...baseObject, name: '', description: '', status: 'active' }
      case 'person':
        return { ...baseObject, name: '', email: '', phone: '' }
      case 'location':
        return { ...baseObject, name: '', address: '', city: '', country: '' }
      default:
        return baseObject
    }
  }

  const loadReferenceLists = async () => {
    setLoadingReferences(true)
    try {
      // Charger en parallèle
      const [projectsRes, peopleRes, locationsRes] = await Promise.all([
        axios.get('/api/projects'),
        axios.get('/api/people'),
        axios.get('/api/locations')
      ])
      
      setProjects(projectsRes.data.projects || [])
      setPeople(peopleRes.data.people || [])
      setLocations(locationsRes.data.locations || [])
    } catch (error) {
      console.error('Erreur chargement listes de référence:', error)
    } finally {
      setLoadingReferences(false)
    }
  }

  const loadObject = async () => {
    setIsLoading(true)
    try {
      // console.log(`🔍 Chargement ${objectType} ${objectId}...`)
      let response
      switch (objectType) {
        case 'task':
          response = await axios.get(`/api/tasks/${objectId}`)
          // console.log('📦 Tâche chargée depuis API:', response.data)
          // console.log('  - project:', response.data.project)
          // console.log('  - persons:', response.data.persons)
          // console.log('  - locationRef:', response.data.locationRef)
          setObject(response.data)
          break
        case 'event':
          response = await axios.get(`/api/events/${objectId}`)
          // console.log('📦 Événement chargé depuis API:', response.data)
          // console.log('  - project:', response.data.project)
          // console.log('  - participants:', response.data.participants)
          // console.log('  - locationRef:', response.data.locationRef)
          setObject(response.data)
          break
        case 'project':
          response = await axios.get(`/api/projects/${objectId}`)
          // console.log('📦 Projet chargé depuis API:', response.data)
          setObject(response.data)
          break
        case 'person':
          response = await axios.get(`/api/people/${objectId}`)
          // console.log('📦 Personne chargée depuis API:', response.data)
          setObject(response.data)
          break
        case 'location':
          response = await axios.get(`/api/locations/${objectId}`)
          // console.log('📦 Lieu chargé depuis API:', response.data)
          setObject(response.data)
          break
        default:
          console.error('Unknown object type:', objectType)
      }
      setEditedData({})
    } catch (error) {
      console.error('Erreur chargement objet:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleSave = async () => {
    // En mode création, on a besoin de données
    if (isCreating && Object.keys(editedData).length === 0) {
      alert('Veuillez remplir au moins les champs obligatoires')
      return
    }

    // En mode édition, si aucune modification, on ferme
    if (!isCreating && Object.keys(editedData).length === 0) {
      onClose()
      return
    }

    setIsSaving(true)
    try {
      // Mapper les noms de champs du frontend vers le backend
      const backendData = { ...editedData }
      
      // Tasks: mapper les références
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
      
      // Events: mapper les références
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
      
      // console.log('Données envoyées au backend:', backendData)
      
      let response
      
      if (isCreating) {
        // MODE CRÉATION : POST
        // console.log(`➕ Création d'un nouveau ${objectType}...`)
        switch (objectType) {
          case 'task':
            response = await axios.post('/api/tasks', backendData)
            break
          case 'event':
            // TODO: Ajouter l'endpoint POST /api/events
            alert('Création d\'événement pas encore implémentée')
            return
          case 'project':
            response = await axios.post('/api/projects', backendData)
            break
          case 'person':
            response = await axios.post('/api/people', backendData)
            break
          case 'location':
            response = await axios.post('/api/locations', backendData)
            break
        }
        
        // console.log('Objet créé:', response.data)
        
        // Notifier le parent avec le nouvel objet
        if (onSave) {
          onSave(response.data)
        }
        
        onClose()
        
      } else {
        // MODE ÉDITION : PATCH
        // console.log(`✏️ Modification de ${objectType} ${objectId}...`)
        switch (objectType) {
          case 'task':
            response = await axios.patch(`/api/tasks/${objectId}`, backendData)
            break
          case 'event':
            response = await axios.patch(`/api/events/${objectId}`, backendData)
            break
          case 'project':
            response = await axios.patch(`/api/projects/${objectId}`, backendData)
            break
          case 'person':
            response = await axios.patch(`/api/people/${objectId}`, backendData)
            break
          case 'location':
            response = await axios.patch(`/api/locations/${objectId}`, backendData)
            break
        }
        
        // console.log('Réponse du backend (avant enrichissement):', response.data)
        
        // Recharger l'objet depuis l'API pour avoir les VRAIES références enrichies
        let enrichedObject
        switch (objectType) {
          case 'task':
            enrichedObject = (await axios.get(`/api/tasks/${objectId}`)).data
            break
          case 'event':
            enrichedObject = (await axios.get(`/api/events/${objectId}`)).data
            break
          case 'project':
            enrichedObject = (await axios.get(`/api/projects/${objectId}`)).data
            break
          case 'person':
            enrichedObject = (await axios.get(`/api/people/${objectId}`)).data
            break
          case 'location':
            enrichedObject = (await axios.get(`/api/locations/${objectId}`)).data
            break
        }
        
        // console.log('Objet enrichi récupéré:', enrichedObject)
        
        // Mettre à jour l'affichage local
        setObject(enrichedObject)
        setEditedData({}) // Reset des modifications
        
        if (onSave) {
          onSave(enrichedObject) // Passer l'objet enrichi
        }
        
        onClose()
      }
    } catch (error) {
      console.error('Erreur sauvegarde:', error)
      alert(`Erreur lors de la sauvegarde: ${error.response?.data?.detail || error.message}`)
    } finally {
      setIsSaving(false)
    }
  }

  const handleChange = (field, value) => {
    setEditedData(prev => ({ ...prev, [field]: value }))
  }

  const getValue = (field) => {
    return editedData[field] !== undefined ? editedData[field] : object?.[field]
  }

  const getIcon = (type) => {
    switch (type) {
      case 'task': return CheckSquare
      case 'event': return Calendar
      case 'project': return Folder
      case 'person': return User
      case 'location': return MapPin
      default: return Folder
    }
  }

  const getColor = (type) => {
    switch (type) {
      case 'task': return 'bg-blue-600'
      case 'event': return 'bg-purple-600'
      case 'project': return 'bg-green-600'
      case 'person': return 'bg-orange-600'
      case 'location': return 'bg-blue-600'
      default: return 'bg-gray-600'
    }
  }

  const getLabel = (type) => {
    switch (type) {
      case 'task': return 'Tâche'
      case 'event': return 'Événement'
      case 'project': return 'Projet'
      case 'person': return 'Personne'
      case 'location': return 'Lieu'
      default: return 'Objet'
    }
  }

  const getTypeLabel = (type) => {
    switch (type) {
      case 'task': return 'une tâche'
      case 'event': return 'un événement'
      case 'project': return 'un projet'
      case 'person': return 'une personne'
      case 'location': return 'un lieu'
      default: return 'un objet'
    }
  }

  // Définition des schémas de champs pour chaque type
  const getFields = () => {
    const commonFieldsReadOnly = [
      { key: 'id', label: 'ID', type: 'text', readOnly: true },
      { key: 'created_at', label: 'Créé le', type: 'datetime', readOnly: true },
      { key: 'updated_at', label: 'Modifié le', type: 'datetime', readOnly: true },
    ]

    // En mode création, ne pas afficher les champs en lecture seule
    const commonFields = isCreating ? [] : commonFieldsReadOnly

    switch (objectType) {
      case 'task':
        return [
          { key: 'title', label: 'Titre', type: 'text', required: true },
          { key: 'description', label: 'Description', type: 'textarea' },
          { key: 'status', label: 'Status', type: 'select', options: ['todo', 'in_progress', 'done'] },
          { key: 'priority', label: 'Priorité', type: 'select', options: ['low', 'normal', 'high', 'urgent'] },
          { key: 'due_date', label: 'Date d\'échéance', type: 'datetime' },
          
          // ✨ Références enrichies (dropdowns intelligents)
          { key: 'project', label: '📁 Projet', type: 'project-ref', showEnriched: true },
          { key: 'persons', label: '👥 Personnes', type: 'person-ref-multi', showEnriched: true },
          { key: 'locationRef', label: '📍 Lieu', type: 'location-ref', showEnriched: true },
          
          { key: 'location', label: 'Lieu (texte libre)', type: 'text' },
          { key: 'tags', label: 'Tags', type: 'array' },
          ...commonFields,
        ]

      case 'event':
        return [
          { key: 'title', label: 'Titre', type: 'text', required: true },
          { key: 'description', label: 'Description', type: 'textarea' },
          { key: 'event_type', label: 'Type', type: 'select', options: ['meeting', 'rdv', 'conference', 'call', 'formation'] },
          { key: 'start_date', label: 'Date début', type: 'datetime', required: true },
          { key: 'end_date', label: 'Date fin', type: 'datetime', required: true },
          { key: 'duration_minutes', label: 'Durée (min)', type: 'number', readOnly: true },
          
          // ✨ Références enrichies (dropdowns intelligents)
          { key: 'project', label: '📁 Projet', type: 'project-ref', showEnriched: true },
          { key: 'participants', label: '👥 Participants', type: 'person-ref-multi', showEnriched: true },
          { key: 'locationRef', label: '📍 Lieu', type: 'location-ref', showEnriched: true },
          
          { key: 'location', label: 'Lieu (texte libre)', type: 'text' },
          { key: 'organizer', label: 'Organisateur', type: 'text' },
          { key: 'status', label: 'Status', type: 'select', options: ['confirmed', 'tentative', 'cancelled'] },
          { key: 'notes', label: 'Notes', type: 'textarea' },
          { key: 'tags', label: 'Tags', type: 'array' },
          ...commonFields,
        ]

      case 'project':
        return [
          { key: 'name', label: 'Nom', type: 'text', required: true },
          { key: 'description', label: 'Description', type: 'textarea' },
          { key: 'status', label: 'Status', type: 'select', options: ['active', 'completed', 'archived'] },
          { key: 'start_date', label: 'Date début', type: 'date' },
          { key: 'end_date', label: 'Date fin', type: 'date' },
          { key: 'tags', label: 'Tags', type: 'array' },
          ...commonFields,
        ]

      case 'person':
        return [
          { key: 'name', label: 'Nom', type: 'text', required: true },
          { key: 'email', label: 'Email', type: 'email' },
          { key: 'phone', label: 'Téléphone', type: 'tel' },
          { key: 'role', label: 'Rôle', type: 'text' },
          { key: 'company', label: 'Entreprise', type: 'text' },
          { key: 'notes', label: 'Notes', type: 'textarea' },
          { key: 'tags', label: 'Tags', type: 'array' },
          ...commonFields,
        ]

      case 'location':
        return [
          { key: 'name', label: 'Nom', type: 'text', required: true },
          { key: 'address', label: 'Adresse', type: 'text' },
          { key: 'city', label: 'Ville', type: 'text' },
          { key: 'country', label: 'Pays', type: 'text' },
          { key: 'notes', label: 'Notes', type: 'textarea' },
          { key: 'is_favorite', label: 'Favori', type: 'boolean' },
          { key: 'tags', label: 'Tags', type: 'array' },
          ...commonFields,
        ]

      default:
        return commonFields
    }
  }

  const renderField = (field) => {
    const value = getValue(field.key)
    const isModified = editedData[field.key] !== undefined

    if (field.readOnly) {
      return (
        <div key={field.key} className="bg-gray-50 p-3 rounded">
          <label className="block text-xs font-medium text-gray-500 mb-1">
            {field.label}
          </label>
          <div className="text-sm text-gray-900">
            {field.type === 'datetime' || field.type === 'date' 
              ? value ? new Date(value).toLocaleString('fr-FR') : '-'
              : value || '-'}
          </div>
        </div>
      )
    }

    switch (field.type) {
      case 'text':
      case 'email':
      case 'tel':
        return (
          <div key={field.key}>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {field.label} {field.required && <span className="text-red-500">*</span>}
            </label>
            <input
              type={field.type}
              value={value || ''}
              onChange={(e) => handleChange(field.key, e.target.value)}
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent ${
                isModified ? 'border-primary bg-blue-50' : 'border-gray-300'
              }`}
            />
          </div>
        )

      case 'number':
        return (
          <div key={field.key}>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {field.label}
            </label>
            <input
              type="number"
              value={value || ''}
              onChange={(e) => handleChange(field.key, parseInt(e.target.value))}
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent ${
                isModified ? 'border-primary bg-blue-50' : 'border-gray-300'
              }`}
            />
          </div>
        )

      case 'textarea':
        return (
          <div key={field.key}>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {field.label}
            </label>
            <textarea
              value={value || ''}
              onChange={(e) => handleChange(field.key, e.target.value)}
              rows="4"
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent resize-none ${
                isModified ? 'border-primary bg-blue-50' : 'border-gray-300'
              }`}
            />
          </div>
        )

      case 'select':
        return (
          <div key={field.key}>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {field.label}
            </label>
            <select
              value={value || ''}
              onChange={(e) => handleChange(field.key, e.target.value)}
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent ${
                isModified ? 'border-primary bg-blue-50' : 'border-gray-300'
              }`}
            >
              <option value="">-- Sélectionner --</option>
              {field.options?.map(opt => (
                <option key={opt} value={opt}>{opt}</option>
              ))}
            </select>
          </div>
        )

      case 'datetime':
      case 'date':
        return (
          <div key={field.key}>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {field.label} {field.required && <span className="text-red-500">*</span>}
            </label>
            <input
              type={field.type === 'datetime' ? 'datetime-local' : 'date'}
              value={value ? new Date(value).toISOString().slice(0, field.type === 'datetime' ? 16 : 10) : ''}
              onChange={(e) => handleChange(field.key, e.target.value ? new Date(e.target.value).toISOString() : null)}
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent ${
                isModified ? 'border-primary bg-blue-50' : 'border-gray-300'
              }`}
            />
          </div>
        )

      case 'boolean':
        return (
          <div key={field.key} className="flex items-center">
            <input
              type="checkbox"
              checked={value || false}
              onChange={(e) => handleChange(field.key, e.target.checked)}
              className="w-4 h-4 text-primary border-gray-300 rounded focus:ring-primary"
            />
            <label className="ml-2 text-sm font-medium text-gray-700">
              {field.label}
            </label>
          </div>
        )

      case 'array':
        const arrayValue = Array.isArray(value) ? value.join(', ') : ''
        return (
          <div key={field.key}>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {field.label}
              <span className="text-xs text-gray-500 ml-2">(séparés par des virgules)</span>
            </label>
            <input
              type="text"
              value={arrayValue}
              onChange={(e) => handleChange(field.key, e.target.value.split(',').map(s => s.trim()).filter(Boolean))}
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent ${
                isModified ? 'border-primary bg-blue-50' : 'border-gray-300'
              }`}
            />
          </div>
        )

      // ✨ NOUVEAUX TYPES : Références enrichies (dropdowns intelligents)
      case 'project-ref':
        return (
          <div key={field.key}>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {field.label}
            </label>
            
            {/* Afficher l'objet enrichi si disponible (mode édition uniquement) */}
            {!isCreating && field.showEnriched && object?.[field.key] && (
              <div className="mb-2 p-2 bg-green-50 border border-green-200 rounded flex items-center gap-2">
                <Folder className="w-4 h-4 text-green-600" />
                <span className="text-sm font-medium text-green-800">
                  {object[field.key].name}
                </span>
                {object[field.key].status && (
                  <span className="text-xs text-green-600">({object[field.key].status})</span>
                )}
              </div>
            )}
            
            {/* Dropdown pour modifier */}
            <select
              value={editedData[field.key] || (object?.[field.key]?.id) || object?.project_id || ''}
              onChange={(e) => handleChange(field.key, e.target.value || null)}
              disabled={loadingReferences}
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent ${
                isModified ? 'border-primary bg-blue-50' : 'border-gray-300'
              }`}
            >
              <option value="">-- Aucun projet --</option>
              {projects.map(proj => (
                <option key={proj.id} value={proj.id}>
                  {proj.name} {proj.status && `(${proj.status})`}
                </option>
              ))}
            </select>
          </div>
        )

      case 'location-ref':
        return (
          <div key={field.key}>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {field.label}
            </label>
            
            {/* Afficher l'objet enrichi si disponible (mode édition uniquement) */}
            {!isCreating && field.showEnriched && object?.[field.key] && (
              <div className="mb-2 p-2 bg-blue-50 border border-blue-200 rounded flex items-center gap-2">
                <MapPin className="w-4 h-4 text-blue-600" />
                <span className="text-sm font-medium text-blue-800">
                  {object[field.key].name}
                </span>
                {object[field.key].city && (
                  <span className="text-xs text-blue-600">({object[field.key].city})</span>
                )}
              </div>
            )}
            
            {/* Dropdown pour modifier */}
            <select
              value={editedData[field.key] || (object?.[field.key]?.id) || object?.location_id || ''}
              onChange={(e) => handleChange(field.key, e.target.value || null)}
              disabled={loadingReferences}
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent ${
                isModified ? 'border-primary bg-blue-50' : 'border-gray-300'
              }`}
            >
              <option value="">-- Aucun lieu --</option>
              {locations.map(loc => (
                <option key={loc.id} value={loc.id}>
                  {loc.name} {loc.city && `- ${loc.city}`}
                </option>
              ))}
            </select>
          </div>
        )

      case 'person-ref-multi':
        // Récupérer les IDs soit depuis editedData, soit depuis l'objet enrichi (persons), soit depuis person_ids
        let currentPersonIds = editedData[field.key]
        if (!currentPersonIds) {
          if (!isCreating && object?.[field.key] && Array.isArray(object[field.key])) {
            // Objet enrichi : extraire les IDs
            currentPersonIds = object[field.key].map(p => p.id)
          } else if (!isCreating && object?.person_ids) {
            // Fallback sur l'ancien format
            currentPersonIds = object.person_ids
          } else {
            currentPersonIds = []
          }
        }
        
        const selectedPeople = people.filter(p => currentPersonIds.includes(p.id))
        const availablePeople = people.filter(p => !currentPersonIds.includes(p.id))
        
        const handleAddPerson = (personId) => {
          if (personId && !currentPersonIds.includes(personId)) {
            handleChange(field.key, [...currentPersonIds, personId])
          }
        }
        
        const handleRemovePerson = (personId) => {
          handleChange(field.key, currentPersonIds.filter(id => id !== personId))
        }
        
        return (
          <div key={field.key}>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {field.label}
            </label>
            
            {/* Liste des personnes sélectionnées avec bouton supprimer */}
            {selectedPeople.length > 0 && (
              <div className="mb-2 space-y-1">
                {selectedPeople.map(person => {
                  const enrichedPerson = !isCreating && field.showEnriched && object?.[field.key]?.find(p => p.id === person.id)
                  const displayPerson = enrichedPerson || person
                  
                  return (
                    <div key={person.id} className="p-2 bg-orange-50 border border-orange-200 rounded flex items-center justify-between gap-2 group hover:bg-orange-100 transition-colors">
                      <div className="flex items-center gap-2">
                        <User className="w-4 h-4 text-orange-600" />
                        <span className="text-sm font-medium text-orange-800">
                          {displayPerson.name}
                        </span>
                        {displayPerson.role && (
                          <span className="text-xs text-orange-600">({displayPerson.role})</span>
                        )}
                        {displayPerson.email && (
                          <span className="text-xs text-gray-500">{displayPerson.email}</span>
                        )}
                      </div>
                      <button
                        type="button"
                        onClick={() => handleRemovePerson(person.id)}
                        className="p-1 rounded hover:bg-red-100 text-red-600 opacity-0 group-hover:opacity-100 transition-opacity"
                        title="Supprimer"
                      >
                        <X className="w-4 h-4" />
                      </button>
                    </div>
                  )
                })}
              </div>
            )}
            
            {/* Dropdown pour ajouter des personnes */}
            {availablePeople.length > 0 && (
              <div className="flex gap-2">
                <select
                  onChange={(e) => {
                    handleAddPerson(e.target.value)
                    e.target.value = '' // Reset après ajout
                  }}
                  disabled={loadingReferences}
                  className={`flex-1 px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent ${
                    isModified ? 'border-primary bg-blue-50' : 'border-gray-300'
                  }`}
                  defaultValue=""
                >
                  <option value="" disabled>+ Ajouter une personne...</option>
                  {availablePeople.map(person => (
                    <option key={person.id} value={person.id}>
                      {person.name} {person.role && `(${person.role})`}
                    </option>
                  ))}
                </select>
              </div>
            )}
            
            {selectedPeople.length === 0 && availablePeople.length === 0 && (
              <p className="text-sm text-gray-500 italic">Aucune personne disponible</p>
            )}
            
            {isModified && (
              <p className="mt-1 text-xs text-blue-600">
                ✓ {selectedPeople.length} personne(s) sélectionnée(s)
              </p>
            )}
          </div>
        )

      default:
        return null
    }
  }

  if (!isOpen) return null

  const Icon = getIcon(objectType)
  const colorClass = getColor(objectType)
  const label = getLabel(objectType)
  const typeLabel = getTypeLabel(objectType)
  const fields = getFields()

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-black bg-opacity-50 z-40 transition-opacity"
        onClick={onClose}
      />

      {/* Slide-over panel */}
      <div className="fixed inset-y-0 right-0 w-full max-w-2xl bg-white shadow-2xl z-50 flex flex-col">
        {/* Header */}
        <div className={`${colorClass} text-white p-6`}>
          <div className="flex items-start justify-between">
            <div className="flex items-center gap-3">
              <Icon className="w-8 h-8" />
              <div>
                <h2 className="text-2xl font-bold">
                  {isCreating ? '➕ Créer' : '✏️ Modifier'} {label}
                </h2>
                <p className="text-sm opacity-90 mt-1">
                  {isCreating 
                    ? `Nouveau ${typeLabel}` 
                    : (object?.title || object?.name || 'Détails')}
                </p>
              </div>
            </div>
            <button
              onClick={onClose}
              className="p-2 hover:bg-white/20 rounded-lg transition"
            >
              <X className="w-6 h-6" />
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6">
          {isLoading ? (
            <div className="text-center py-12">
              <p className="text-gray-500">Chargement...</p>
            </div>
          ) : object ? (
            <div className="space-y-4">
              {fields.map(field => renderField(field))}
            </div>
          ) : (
            <div className="text-center py-12">
              <p className="text-gray-500">Objet introuvable</p>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="border-t border-gray-200 p-6 flex justify-between items-center bg-gray-50">
          <div className="text-sm text-gray-500">
            {isCreating ? (
              <span className="text-primary font-medium">
                Nouveau {typeLabel}
              </span>
            ) : (
              Object.keys(editedData).length > 0 && (
                <span className="text-primary font-medium">
                  {Object.keys(editedData).length} champ(s) modifié(s)
                </span>
              )
            )}
          </div>
          <div className="flex gap-3">
            <button
              onClick={onClose}
              className="px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-lg transition"
            >
              Annuler
            </button>
            <button
              onClick={handleSave}
              disabled={isSaving}
              className="flex items-center gap-2 px-6 py-2 bg-primary text-white rounded-lg hover:bg-blue-700 transition disabled:opacity-50"
            >
              <Save className="w-4 h-4" />
              {isSaving 
                ? (isCreating ? 'Création...' : 'Enregistrement...') 
                : (isCreating ? 'Créer' : 'Enregistrer')}
            </button>
          </div>
        </div>
      </div>
    </>
  )
}