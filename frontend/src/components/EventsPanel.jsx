import { useState, useEffect } from 'react'
import { ChevronLeft, ChevronRight, Calendar as CalendarIcon, Clock, MapPin, Users, Folder, X, Link2 } from 'lucide-react'
import axios from 'axios'

export default function EventsPanel({ events, filter, onEventsChange, onFilterChange, onAddReference, onOpenDetail }) {
  const [allEvents, setAllEvents] = useState([])
  const [currentWeekStart, setCurrentWeekStart] = useState(getWeekStart(new Date()))
  const [isLoading, setIsLoading] = useState(false)

  // Obtenir le début de la semaine (lundi)
  function getWeekStart(date) {
    const d = new Date(date)
    const day = d.getDay()
    const diff = d.getDate() - day + (day === 0 ? -6 : 1) // Ajuster pour que lundi soit le premier jour
    return new Date(d.setDate(diff))
  }

  // Formater une date
  function formatDate(date) {
    return new Date(date).toLocaleDateString('fr-FR', {
      weekday: 'long',
      day: 'numeric',
      month: 'long'
    })
  }

  // Formater l'heure
  function formatTime(date) {
    return new Date(date).toLocaleTimeString('fr-FR', {
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  // Calculer la fin de semaine
  function getWeekEnd(weekStart) {
    const end = new Date(weekStart)
    end.setDate(end.getDate() + 6)
    end.setHours(23, 59, 59, 999)
    return end
  }

  // Charger les événements de la semaine
  async function loadWeekEvents() {
    setIsLoading(true)
    try {
      const weekEnd = getWeekEnd(currentWeekStart)
      
      const params = {
        start_date_from: currentWeekStart.toISOString(),
        start_date_to: weekEnd.toISOString(),
        limit: 50
      }
      
      // Ajouter le filtre si présent
      if (filter) {
        if (filter.type === 'project') {
          params.project_id = filter.id
        } else if (filter.type === 'location') {
          params.location_id = filter.id
        }
      }
      
      const response = await axios.get('/api/events', { params })
      
      setAllEvents(response.data.events || [])
      if (onEventsChange) {
        onEventsChange(response.data.events || [])
      }
    } catch (error) {
      console.error('Erreur chargement événements:', error)
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    loadWeekEvents()
  }, [currentWeekStart, filter])

  useEffect(() => {
    // Mettre à jour quand les events changent depuis la conversation
    if (events && events.length >= 0) {
      setAllEvents(events)
    }
  }, [events])

  // Navigation semaine
  function goToPreviousWeek() {
    const prev = new Date(currentWeekStart)
    prev.setDate(prev.getDate() - 7)
    setCurrentWeekStart(prev)
  }

  function goToNextWeek() {
    const next = new Date(currentWeekStart)
    next.setDate(next.getDate() + 7)
    setCurrentWeekStart(next)
  }

  function goToCurrentWeek() {
    setCurrentWeekStart(getWeekStart(new Date()))
  }

  // Grouper les événements par jour
  function groupEventsByDay(events) {
    const grouped = {}
    const weekEnd = getWeekEnd(currentWeekStart)
    
    // Initialiser tous les jours de la semaine
    for (let i = 0; i < 7; i++) {
      const day = new Date(currentWeekStart)
      day.setDate(day.getDate() + i)
      const key = day.toISOString().split('T')[0]
      grouped[key] = []
    }
    
    // Grouper les événements
    events.forEach(event => {
      const eventDate = new Date(event.start_date)
      if (eventDate >= currentWeekStart && eventDate <= weekEnd) {
        const key = eventDate.toISOString().split('T')[0]
        if (grouped[key]) {
          grouped[key].push(event)
        }
      }
    })
    
    // Trier chaque jour par heure
    Object.keys(grouped).forEach(key => {
      grouped[key].sort((a, b) => 
        new Date(a.start_date) - new Date(b.start_date)
      )
    })
    
    return grouped
  }

  const groupedEvents = groupEventsByDay(allEvents)
  const weekEnd = getWeekEnd(currentWeekStart)
  const isCurrentWeek = 
    getWeekStart(new Date()).toDateString() === currentWeekStart.toDateString()

  // Couleurs par type d'événement
  function getEventColor(eventType) {
    switch (eventType) {
      case 'meeting':
        return 'bg-blue-100 border-blue-300 text-blue-900'
      case 'rdv':
        return 'bg-purple-100 border-purple-300 text-purple-900'
      case 'conference':
        return 'bg-green-100 border-green-300 text-green-900'
      case 'call':
        return 'bg-yellow-100 border-yellow-300 text-yellow-900'
      case 'formation':
        return 'bg-pink-100 border-pink-300 text-pink-900'
      default:
        return 'bg-gray-100 border-gray-300 text-gray-900'
    }
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header avec navigation */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between mb-3">
          <h2 className="font-semibold text-gray-900">📅 Calendrier</h2>
          
          <button
            onClick={goToCurrentWeek}
            disabled={isCurrentWeek}
            className="text-xs px-3 py-1 rounded-lg bg-primary text-white hover:bg-blue-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Aujourd'hui
          </button>
        </div>

        {/* Sélecteur de semaine */}
        <div className="flex items-center justify-between">
          <button
            onClick={goToPreviousWeek}
            className="p-2 hover:bg-gray-100 rounded-lg transition"
          >
            <ChevronLeft className="w-5 h-5" />
          </button>
          
          <div className="text-center">
            <div className="text-sm font-medium text-gray-900">
              Semaine du {formatDate(currentWeekStart)}
            </div>
            <div className="text-xs text-gray-500">
              au {formatDate(weekEnd)}
            </div>
          </div>
          
          <button
            onClick={goToNextWeek}
            className="p-2 hover:bg-gray-100 rounded-lg transition"
          >
            <ChevronRight className="w-5 h-5" />
          </button>
        </div>
        
        {/* Indicateur de filtre actif */}
        {filter && (
          <div className="mt-3 flex items-center gap-2 text-xs bg-blue-50 border border-blue-200 rounded-lg px-3 py-2">
            <span className="text-gray-700">
              Filtre : <span className="font-medium">{filter.label}</span>
            </span>
            <button
              onClick={() => onFilterChange?.(null)}
              className="ml-auto p-1 hover:bg-blue-100 rounded transition"
              title="Retirer le filtre"
            >
              <X className="w-3 h-3" />
            </button>
          </div>
        )}
      </div>

      {/* Liste des événements par jour */}
      <div className="flex-1 overflow-y-auto p-4 space-y-6">
        {isLoading ? (
          <div className="text-center text-gray-500 py-8">
            <p className="text-sm">Chargement...</p>
          </div>
        ) : (
          Object.keys(groupedEvents).map(dateKey => {
            const dayEvents = groupedEvents[dateKey]
            const date = new Date(dateKey + 'T12:00:00')
            const isToday = date.toDateString() === new Date().toDateString()
            
            return (
              <div key={dateKey} className="space-y-2">
                {/* En-tête du jour */}
                <div className={`flex items-center gap-2 pb-2 border-b ${
                  isToday ? 'border-primary' : 'border-gray-200'
                }`}>
                  <CalendarIcon className={`w-4 h-4 ${
                    isToday ? 'text-primary' : 'text-gray-400'
                  }`} />
                  <h3 className={`text-sm font-medium ${
                    isToday ? 'text-primary' : 'text-gray-700'
                  }`}>
                    {formatDate(date)}
                    {isToday && ' (Aujourd\'hui)'}
                  </h3>
                  <span className="text-xs text-gray-500">
                    ({dayEvents.length})
                  </span>
                </div>

                {/* Événements du jour */}
                {dayEvents.length === 0 ? (
                  <p className="text-xs text-gray-400 italic pl-6">
                    Aucun événement
                  </p>
                ) : (
                  <div className="space-y-2 pl-2">
                    {dayEvents.map(event => (
                      <div
                        key={event.id}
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
                            onClick={async () => {
                              if (!confirm('Supprimer cet événement ?')) return
                              try {
                                await axios.delete(`/api/events/${event.id}`)
                                loadWeekEvents()
                              } catch (error) {
                                console.error('Erreur suppression événement:', error)
                                alert('Erreur lors de la suppression')
                              }
                            }}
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
                          {event.person_ids && event.person_ids.length > 0 && (
                            <div className="flex items-center gap-1 text-xs">
                              <Users className="w-3 h-3" />
                              <span>{event.person_ids.length} participant(s)</span>
                            </div>
                          )}

                          {/* Projet */}
                          {event.project_id && (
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
                              <span className="font-medium">
                                {event.project_name || event.project_id}
                              </span>
                            </button>
                          )}

                          {/* Type d'événement */}
                          <div className="flex items-center gap-2 mt-2">
                            <span className="text-xs px-2 py-0.5 bg-white rounded-full">
                              {event.event_type}
                            </span>
                            {event.status !== 'confirmed' && (
                              <span className={`text-xs px-2 py-0.5 rounded-full ${
                                event.status === 'cancelled' 
                                  ? 'bg-red-200 text-red-900'
                                  : 'bg-yellow-200 text-yellow-900'
                              }`}>
                                {event.status}
                              </span>
                            )}
                          </div>

                          {/* Description */}
                          {event.description && (
                            <p className="text-xs text-gray-600 mt-2 line-clamp-2">
                              {event.description}
                            </p>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )
          })
        )}

        {/* Message si aucun événement dans la semaine */}
        {!isLoading && allEvents.length === 0 && (
          <div className="text-center text-gray-500 py-8">
            <CalendarIcon className="w-12 h-12 mx-auto mb-2 text-gray-300" />
            <p className="text-sm font-medium">Aucun événement cette semaine</p>
            <p className="text-xs mt-1">
              Les événements créés par conversation apparaîtront ici
            </p>
          </div>
        )}
      </div>
    </div>
  )
}

