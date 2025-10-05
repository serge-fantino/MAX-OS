import { X, Calendar, CheckSquare, Folder, User, MapPin } from 'lucide-react'

export default function ContextReferences({ references, onRemove }) {
  if (!references || references.length === 0) {
    return null
  }

  const getIcon = (type) => {
    switch (type) {
      case 'event':
        return Calendar
      case 'task':
        return CheckSquare
      case 'project':
        return Folder
      case 'person':
        return User
      case 'location':
        return MapPin
      default:
        return Folder
    }
  }

  const getColor = (type) => {
    switch (type) {
      case 'event':
        return 'bg-purple-100 border-purple-300 text-purple-900'
      case 'task':
        return 'bg-blue-100 border-blue-300 text-blue-900'
      case 'project':
        return 'bg-green-100 border-green-300 text-green-900'
      case 'person':
        return 'bg-orange-100 border-orange-300 text-orange-900'
      case 'location':
        return 'bg-pink-100 border-pink-300 text-pink-900'
      default:
        return 'bg-gray-100 border-gray-300 text-gray-900'
    }
  }

  const handleClearAll = () => {
    references.forEach(ref => onRemove(ref))
  }

  return (
    <div className="relative flex flex-wrap gap-2 mb-3 p-3 bg-blue-50 border border-blue-200 rounded-lg">
      <span className="text-xs font-semibold text-blue-700 flex items-center mr-2">
        📎 Contexte :
      </span>
      {references.map((ref) => {
        const Icon = getIcon(ref.type)
        return (
          <div
            key={`${ref.type}-${ref.id}`}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full border text-sm ${getColor(ref.type)}`}
          >
            <Icon className="w-3.5 h-3.5" />
            <span className="font-medium">{ref.label}</span>
            <button
              onClick={() => onRemove(ref)}
              className="ml-1 p-0.5 hover:bg-black/10 rounded-full transition"
              title="Retirer du contexte"
            >
              <X className="w-3 h-3" />
            </button>
          </div>
        )
      })}
      <button
        onClick={handleClearAll}
        className="ml-auto text-xs text-blue-600 hover:text-blue-800 hover:bg-blue-100 px-2 py-1 rounded transition flex items-center gap-1"
        title="Effacer tout le contexte"
      >
        <X className="w-3.5 h-3.5" />
        Tout effacer
      </button>
    </div>
  )
}

