import { Calendar, MapPin, User, CheckCircle2, X, Link2, Folder, Users, Play, CheckCircle } from 'lucide-react'

export default function TaskCard({ task, onUpdate, onDelete, priorityColor, onAddReference, onOpenDetail }) {
  const formatDate = (dateString) => {
    if (!dateString) return ''
    const date = new Date(dateString)
    const now = new Date()
    const diffDays = Math.floor((date - now) / (1000 * 60 * 60 * 24))

    if (diffDays === 0) return "Aujourd'hui"
    if (diffDays === 1) return 'Demain'
    if (diffDays === -1) return 'Hier'
    if (diffDays > 1 && diffDays < 7) return `Dans ${diffDays} jours`
    
    return date.toLocaleDateString('fr-FR', { 
      day: 'numeric', 
      month: 'short' 
    })
  }

  const handleToggleDone = () => {
    const newStatus = task.status === 'done' ? 'todo' : 'done'
    onUpdate(task.id, { status: newStatus })
  }

  const handleStatusChange = (newStatus) => {
    onUpdate(task.id, { status: newStatus })
  }

  return (
    <div
      onDoubleClick={() => onOpenDetail?.('task', task.id)}
      className={`p-3 rounded-lg border-2 ${priorityColor} transition-all hover:shadow-md relative group cursor-pointer`}
      title="Double-click pour voir les détails"
    >
      {/* Action buttons (appear on hover) */}
      <div className="absolute top-2 right-2 flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
        {onAddReference && (
          <button
            onClick={() => onAddReference({
              type: 'task',
              id: task.id,
              label: task.title,
              data: task
            })}
            className="bg-white rounded-full p-1 hover:bg-blue-50 transition"
            title="Ajouter au contexte de conversation"
          >
            <Link2 className="w-4 h-4 text-blue-600" />
          </button>
        )}
        <button
          onClick={() => onDelete(task.id)}
          className="bg-white rounded-full p-1 hover:bg-red-50 transition"
          title="Supprimer"
        >
          <X className="w-4 h-4 text-red-600" />
        </button>
      </div>

      {/* Header */}
      <div className="flex items-start gap-2 mb-2">
        <div className="flex flex-col gap-1 mt-0.5 flex-shrink-0">
          <button
            onClick={handleToggleDone}
            title="Marquer comme terminé"
          >
            <CheckCircle2
              className={`w-5 h-5 ${
                task.status === 'done'
                  ? 'text-green-600 fill-green-100'
                  : 'text-gray-400'
              }`}
            />
          </button>
          {task.status === 'todo' && (
            <button
              onClick={() => handleStatusChange('in_progress')}
              title="Marquer en cours"
              className="opacity-0 group-hover:opacity-100 transition-opacity"
            >
              <Play className="w-4 h-4 text-blue-500" />
            </button>
          )}
          {task.status === 'in_progress' && (
            <button
              onClick={() => handleStatusChange('done')}
              title="Marquer comme terminé"
              className="opacity-0 group-hover:opacity-100 transition-opacity"
            >
              <CheckCircle className="w-4 h-4 text-green-500" />
            </button>
          )}
        </div>
        <div className="flex-1">
          <h3
            className={`font-medium text-sm ${
              task.status === 'done' ? 'line-through text-gray-500' : 'text-gray-900'
            }`}
          >
            {task.title}
          </h3>
          {task.status === 'in_progress' && (
            <div className="flex items-center gap-1 mt-1">
              <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse"></div>
              <span className="text-xs text-blue-600 font-medium">En cours</span>
            </div>
          )}
        </div>
      </div>

      {/* Description */}
      {task.description && (
        <p className="text-xs text-gray-600 mb-2 line-clamp-2">
          {task.description}
        </p>
      )}

      {/* Metadata */}
      <div className="space-y-1">
        {task.due_date && (
          <div className="flex items-center gap-1 text-xs text-gray-600">
            <Calendar className="w-3 h-3" />
            <span>{formatDate(task.due_date)}</span>
          </div>
        )}

        {task.location && (
          <div className="flex items-center gap-1 text-xs text-gray-600">
            <MapPin className="w-3 h-3" />
            <span>{task.location}</span>
          </div>
        )}

        {/* Projets associés */}
        {task.project && (
          <div className="flex items-center gap-1 text-xs">
            <button
              onClick={() => onAddReference?.({
                type: 'project',
                id: task.project.id,
                label: task.project.name,
                data: task.project
              })}
              className="flex items-center gap-1 hover:bg-white hover:shadow-sm rounded px-1 py-0.5 transition-all"
              title="Voir le projet"
            >
              <Folder className="w-3 h-3 text-blue-600" />
              <span className="font-medium text-blue-600">{task.project.name}</span>
            </button>
          </div>
        )}

        {/* Personnes assignées */}
        {task.persons && task.persons.length > 0 && (
          <div className="flex items-center gap-1 text-xs">
            <Users className="w-3 h-3 text-gray-600" />
            <div className="flex flex-wrap gap-1">
              {task.persons.map((person, index) => (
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
        {!task.persons && task.person_ids && task.person_ids.length > 0 && (
          <div className="flex items-center gap-1 text-xs text-gray-600">
            <User className="w-3 h-3" />
            <span>{task.person_ids.length} personne(s)</span>
          </div>
        )}
      </div>

      {/* Tags */}
      {task.tags && task.tags.length > 0 && (
        <div className="flex flex-wrap gap-1 mt-2">
          {task.tags.map((tag, index) => (
            <span
              key={index}
              className="px-2 py-0.5 text-xs bg-white rounded-full border border-gray-300"
            >
              {tag}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}

