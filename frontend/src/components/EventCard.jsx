import { Clock, MapPin, Users, Folder, X, Link2 } from 'lucide-react'

export default function EventCard({ event, onAddReference, onOpenDetail, onDelete, onFilterChange }) {
  const formatTime = (dateString) => {
    if (!dateString) return ''
    const date = new Date(dateString)
    return date.toLocaleTimeString('fr-FR', { 
      hour: '2-digit', 
      minute: '2-digit' 
    })
  }

  const getEventColor = (eventType) => {
    switch (eventType) {
      case 'meeting': return 'border-blue-500 bg-blue-50'
      case 'deadline': return 'border-red-500 bg-red-50'
      case 'reminder': return 'border-yellow-500 bg-yellow-50'
      case 'personal': return 'border-green-500 bg-green-50'
      default: return 'border-gray-500 bg-gray-50'
    }
  }

  return (
    <div
      onDoubleClick={() => onOpenDetail?.('event', event.id)}
      className={`p-3 rounded-lg border-l-4 ${getEventColor(event.event_type)} relative group cursor-pointer`}
      title="Double-click pour voir les détails"
    >
      {/* Boutons d'action (apparaissent au hover) */}
      <div className="absolute top-2 right-2 flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
        {onAddReference && (
          <button
            onClick={() => onAddReference({
              type: 'event',
              id: event.id,
              label: event.title,
              data: event
            })}
            className="bg-white rounded-full p-1.5 hover:bg-blue-50 shadow-sm transition"
            title="Ajouter au contexte de conversation"
          >
            <Link2 className="w-3.5 h-3.5 text-blue-600" />
          </button>
        )}
        <button
          onClick={onDelete}
          className="bg-white rounded-full p-1.5 hover:bg-red-50 shadow-sm transition"
          title="Supprimer"
        >
          <X className="w-3.5 h-3.5 text-red-600" />
        </button>
      </div>
      
      {/* Titre et heure */}
      <div className="flex items-start justify-between gap-2 mb-1 pr-8">
        <h4 className="font-medium text-sm flex-1">
          {event.title}
        </h4>
        <span className="text-xs font-mono bg-white px-2 py-0.5 rounded">
          {formatTime(event.start_date)}
        </span>
      </div>

      {/* Détails */}
      <div className="space-y-1">
        {/* Durée */}
        <div className="flex items-center gap-1 text-xs">
          <Clock className="w-3 h-3" />
          <span>{event.duration_minutes} min</span>
          <span className="text-gray-400">•</span>
          <span>{formatTime(event.end_date)}</span>
        </div>

        {/* Lieu */}
        {event.location && (
          <div className="flex items-center gap-1 text-xs">
            <MapPin className="w-3 h-3" />
            <span>{event.location}</span>
          </div>
        )}

        {/* Participants */}
        {event.participants && event.participants.length > 0 && (
          <div className="flex items-center gap-1 text-xs">
            <Users className="w-3 h-3" />
            <div className="flex flex-wrap gap-1">
              {event.participants.map((person, index) => (
                <button
                  key={index}
                  onClick={() => onAddReference?.({
                    type: 'person',
                    id: person.id,
                    label: person.name,
                    data: person
                  })}
                  className="hover:bg-white hover:shadow-sm rounded px-1 py-0.5 transition-all"
                  title={`Voir ${person.name}`}
                >
                  <span className="font-medium text-gray-700">{person.name}</span>
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Fallback pour l'ancien format */}
        {!event.participants && event.person_ids && event.person_ids.length > 0 && (
          <div className="flex items-center gap-1 text-xs">
            <Users className="w-3 h-3" />
            <span>{event.person_ids.length} participant(s)</span>
          </div>
        )}

        {/* Projet */}
        {event.project && (
          <button
            onClick={() => onFilterChange?.({
              type: 'project',
              id: event.project.id,
              label: event.project.name
            })}
            className="flex items-center gap-1 text-xs hover:bg-white hover:shadow-sm rounded px-1 py-0.5 transition-all"
            title="Filtrer par ce projet"
          >
            <Folder className="w-3 h-3" />
            <span className="font-medium text-blue-600">
              {event.project.name}
            </span>
          </button>
        )}

        {/* Fallback pour l'ancien format */}
        {!event.project && event.project_id && (
          <button
            onClick={() => onFilterChange?.({
              type: 'project',
              id: event.project_id,
              label: event.project_name || event.project_id
            })}
            className="flex items-center gap-1 text-xs hover:bg-white hover:shadow-sm rounded px-1 py-0.5 transition-all"
            title="Filtrer par ce projet"
          >
            <Folder className="w-3 h-3" />
            <span className="font-medium text-blue-600">
              {event.project_name || event.project_id}
            </span>
          </button>
        )}

        {/* Type d'événement */}
        <div className="flex items-center gap-2 mt-2">
          <span className="text-xs px-2 py-0.5 bg-white rounded-full">
            {event.event_type}
          </span>
        </div>
      </div>
    </div>
  )
}
