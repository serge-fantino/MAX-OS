import { useState, useEffect } from 'react'
import { Folder, User, MapPin, Link2, Search, X, Plus } from 'lucide-react'
import axios from 'axios'

export default function ObjectsPanel({ onAddReference, onOpenDetail }) {
  const [objectType, setObjectType] = useState('project') // 'project', 'person', 'location'
  const [objects, setObjects] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')

  useEffect(() => {
    loadObjects()
  }, [objectType])

  const loadObjects = async () => {
    setIsLoading(true)
    try {
      let response
      if (objectType === 'project') {
        response = await axios.get('/api/projects?limit=50')
        setObjects(response.data.projects || [])
      } else if (objectType === 'person') {
        response = await axios.get('/api/people?limit=50')
        setObjects(response.data.people || [])
      } else if (objectType === 'location') {
        response = await axios.get('/api/locations?limit=50')
        setObjects(response.data.locations || [])
      }
    } catch (error) {
      console.error(`Erreur chargement ${objectType}s:`, error)
      setObjects([])
    } finally {
      setIsLoading(false)
    }
  }

  const filteredObjects = objects.filter(obj => {
    if (!searchQuery) return true
    const searchLower = searchQuery.toLowerCase()
    return (
      obj.name?.toLowerCase().includes(searchLower) ||
      obj.description?.toLowerCase().includes(searchLower) ||
      obj.role?.toLowerCase().includes(searchLower) ||
      obj.city?.toLowerCase().includes(searchLower)
    )
  })

  const getIcon = (type) => {
    switch (type) {
      case 'project': return Folder
      case 'person': return User
      case 'location': return MapPin
      default: return Folder
    }
  }

  const getColor = (type) => {
    switch (type) {
      case 'project': return 'bg-green-100 border-green-300 text-green-900'
      case 'person': return 'bg-orange-100 border-orange-300 text-orange-900'
      case 'location': return 'bg-blue-100 border-blue-300 text-blue-900'
      default: return 'bg-gray-100 border-gray-300 text-gray-900'
    }
  }

  const getLabel = (type) => {
    switch (type) {
      case 'project': return 'Projets'
      case 'person': return 'Personnes'
      case 'location': return 'Lieux'
      default: return 'Objets'
    }
  }

  const handleCreate = () => {
    // Ouvrir le panneau de détail en mode création (avec id = null)
    onOpenDetail?.(objectType, null)
  }

  const handleDelete = async (id) => {
    const typeLabel = getLabel(objectType).slice(0, -1) // Enlever le 's'
    if (!window.confirm(`Êtes-vous sûr de vouloir supprimer ce ${typeLabel.toLowerCase()} ?`)) {
      return
    }

    try {
      let endpoint
      if (objectType === 'project') {
        endpoint = `/api/projects/${id}`
      } else if (objectType === 'person') {
        endpoint = `/api/people/${id}`
      } else if (objectType === 'location') {
        endpoint = `/api/locations/${id}`
      }

      await axios.delete(endpoint)
      
      // Rafraîchir la liste
      loadObjects()
    } catch (error) {
      console.error(`Erreur suppression ${objectType}:`, error)
      alert(`Impossible de supprimer: ${error.response?.data?.detail || error.message}`)
    }
  }

  const ObjectCard = ({ obj, type }) => {
    const Icon = getIcon(type)
    return (
      <div
        onDoubleClick={() => onOpenDetail?.(type, obj.id)}
        className={`p-3 rounded-lg border-2 ${getColor(type)} transition-all hover:shadow-md relative group cursor-pointer`}
      >
        {/* Header */}
        <div className="flex items-start justify-between gap-2 mb-2">
          <div className="flex items-center gap-2 min-w-0 flex-1">
            <Icon className="w-4 h-4 flex-shrink-0" />
            <span className="font-medium text-sm truncate">
              {obj.name}
            </span>
          </div>
          
          <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
            {/* Bouton Link */}
            <button
              onClick={(e) => {
                e.stopPropagation()
                onAddReference?.({ type, id: obj.id, label: obj.name })
              }}
              className="p-1 hover:bg-black/10 rounded transition"
              title="Ajouter aux références"
            >
              <Link2 className="w-3 h-3" />
            </button>
            
            {/* Bouton Delete */}
            <button
              onClick={(e) => {
                e.stopPropagation()
                handleDelete(obj.id)
              }}
              className="p-1 hover:bg-red-200 rounded transition text-red-600"
              title="Supprimer"
            >
              <X className="w-3 h-3" />
            </button>
          </div>
        </div>

        {/* Details */}
        <div className="space-y-1 text-xs">
          {/* Project specific */}
          {type === 'project' && (
            <>
              {obj.status && (
                <div className="flex items-center gap-1">
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                    obj.status === 'active' ? 'bg-green-200 text-green-900' :
                    obj.status === 'completed' ? 'bg-gray-200 text-gray-900' :
                    'bg-yellow-200 text-yellow-900'
                  }`}>
                    {obj.status}
                  </span>
                </div>
              )}
            </>
          )}

          {/* Person specific */}
          {type === 'person' && (
            <>
              {obj.role && (
                <div className="text-gray-600">
                  🎭 {obj.role}
                </div>
              )}
              {obj.email && (
                <div className="text-gray-600">
                  ✉️ {obj.email}
                </div>
              )}
            </>
          )}

          {/* Location specific */}
          {type === 'location' && (
            <>
              {obj.city && (
                <div className="text-gray-600">
                  📍 {obj.city}
                </div>
              )}
              {obj.address && (
                <div className="text-gray-600 line-clamp-1">
                  {obj.address}
                </div>
              )}
            </>
          )}
        </div>

        {/* Description */}
        {obj.description && (
          <div className="mt-2 text-xs text-gray-600 line-clamp-2">
            {obj.description}
          </div>
        )}
      </div>
    )
  }

  return (
    <div className="h-full flex flex-col bg-white">
      {/* Header */}
      <div className="p-4 border-b border-gray-200 space-y-3">
        <h2 className="font-semibold text-gray-900">📦 Objets</h2>

        {/* Type selector */}
        <div className="flex gap-2">
          <button
            onClick={() => setObjectType('project')}
            className={`flex-1 flex items-center justify-center gap-2 px-3 py-2 text-sm rounded-lg transition ${
              objectType === 'project'
                ? 'bg-green-100 text-green-900 border-2 border-green-300'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            <Folder className="w-4 h-4" />
            Projets
          </button>
          <button
            onClick={() => setObjectType('person')}
            className={`flex-1 flex items-center justify-center gap-2 px-3 py-2 text-sm rounded-lg transition ${
              objectType === 'person'
                ? 'bg-orange-100 text-orange-900 border-2 border-orange-300'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            <User className="w-4 h-4" />
            Personnes
          </button>
          <button
            onClick={() => setObjectType('location')}
            className={`flex-1 flex items-center justify-center gap-2 px-3 py-2 text-sm rounded-lg transition ${
              objectType === 'location'
                ? 'bg-blue-100 text-blue-900 border-2 border-blue-300'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            <MapPin className="w-4 h-4" />
            Lieux
          </button>
        </div>

        {/* Search and Create */}
        <div className="flex gap-2">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder={`Rechercher des ${getLabel(objectType).toLowerCase()}...`}
              className="w-full pl-10 pr-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
            />
          </div>
          
          {/* Bouton Créer */}
          <button
            onClick={handleCreate}
            className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-dark transition flex items-center gap-2 text-sm font-medium"
            title={`Créer un ${getLabel(objectType).slice(0, -1).toLowerCase()}`}
          >
            <Plus className="w-4 h-4" />
            Créer
          </button>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-4">
        {isLoading ? (
          <div className="text-center text-gray-500 py-8">
            <p className="text-sm">Chargement...</p>
          </div>
        ) : filteredObjects.length === 0 ? (
          <div className="text-center text-gray-500 py-8">
            <p className="text-sm">
              {searchQuery 
                ? `Aucun ${getLabel(objectType).toLowerCase()} trouvé`
                : `Aucun ${getLabel(objectType).toLowerCase()}`
              }
            </p>
            <button
              onClick={handleCreate}
              className="mt-4 px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-dark transition text-sm"
            >
              Créer le premier
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 xl:grid-cols-2 gap-3">
            {filteredObjects.map((obj) => (
              <ObjectCard key={obj.id} obj={obj} type={objectType} />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}