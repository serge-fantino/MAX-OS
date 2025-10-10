import { useState, useEffect } from 'react'
import { ChevronLeft, ChevronRight, Calendar as CalendarIcon, X, CheckSquare, Clock } from 'lucide-react'
import EventCard from './EventCard'
import TaskCard from './TaskCard'
import axios from 'axios'

export default function CalendarPanel({ events, tasks, filter, onEventsChange, onTasksChange, onFilterChange, onAddReference, onOpenDetail }) {
  const [allEvents, setAllEvents] = useState([])
  const [allTasks, setAllTasks] = useState([])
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

  // Charger les tâches avec deadlines de la semaine
  async function loadWeekTasks() {
    try {
      const weekEnd = getWeekEnd(currentWeekStart)
      
      const params = {
        due_date_from: currentWeekStart.toISOString(),
        due_date_to: weekEnd.toISOString(),
        limit: 50
      }
      
      // Ajouter le filtre si présent
      if (filter) {
        if (filter.type === 'project') {
          params.project_id = filter.id
        } else if (filter.type === 'person') {
          params.person_id = filter.id
        }
      }
      
      const response = await axios.get('/api/tasks', { params })
      
      setAllTasks(response.data.tasks || [])
      if (onTasksChange) {
        onTasksChange(response.data.tasks || [])
      }
    } catch (error) {
      console.error('Erreur chargement tâches:', error)
    }
  }

  useEffect(() => {
    loadWeekEvents()
    loadWeekTasks()
  }, [currentWeekStart, filter])

  useEffect(() => {
    // Mettre à jour quand les events changent depuis la conversation
    if (events && events.length >= 0) {
      setAllEvents(events)
    }
  }, [events])

  useEffect(() => {
    // Mettre à jour quand les tasks changent depuis la conversation
    if (tasks && tasks.length >= 0) {
      setAllTasks(tasks)
    }
  }, [tasks])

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

  // Grouper les événements et tâches par jour
  function groupItemsByDay(events, tasks) {
    const grouped = {}
    const weekEnd = getWeekEnd(currentWeekStart)
    
    // Initialiser tous les jours de la semaine
    for (let i = 0; i < 7; i++) {
      const day = new Date(currentWeekStart)
      day.setDate(day.getDate() + i)
      const key = day.toISOString().split('T')[0]
      grouped[key] = { events: [], tasks: [] }
    }
    
    // Grouper les événements
    events.forEach(event => {
      const eventDate = new Date(event.start_date)
      if (eventDate >= currentWeekStart && eventDate <= weekEnd) {
        const key = eventDate.toISOString().split('T')[0]
        if (grouped[key]) {
          grouped[key].events.push(event)
        }
      }
    })
    
    // Grouper les tâches avec deadlines
    tasks.forEach(task => {
      if (task.due_date) {
        const taskDate = new Date(task.due_date)
        if (taskDate >= currentWeekStart && taskDate <= weekEnd) {
          const key = taskDate.toISOString().split('T')[0]
          if (grouped[key]) {
            grouped[key].tasks.push(task)
          }
        }
      }
    })
    
    // Trier chaque jour par heure (événements) et par deadline (tâches)
    Object.keys(grouped).forEach(key => {
      grouped[key].events.sort((a, b) => 
        new Date(a.start_date) - new Date(b.start_date)
      )
      grouped[key].tasks.sort((a, b) => 
        new Date(a.due_date) - new Date(b.due_date)
      )
    })
    
    return grouped
  }

  const groupedItems = groupItemsByDay(allEvents, allTasks)
  const weekEnd = getWeekEnd(currentWeekStart)
  const isCurrentWeek = 
    getWeekStart(new Date()).toDateString() === currentWeekStart.toDateString()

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
          Object.keys(groupedItems).map(dateKey => {
            const dayItems = groupedItems[dateKey]
            const dayEvents = dayItems.events
            const dayTasks = dayItems.tasks
            const date = new Date(dateKey + 'T12:00:00')
            const isToday = date.toDateString() === new Date().toDateString()
            const totalItems = dayEvents.length + dayTasks.length
            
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
                    ({totalItems} élément{totalItems > 1 ? 's' : ''})
                  </span>
                </div>

                {/* Contenu du jour */}
                {totalItems === 0 ? (
                  <p className="text-xs text-gray-400 italic pl-6">
                    Aucun événement ou tâche
                  </p>
                ) : (
                  <div className="space-y-3 pl-2">
                    {/* Événements */}
                    {dayEvents.length > 0 && (
                      <div className="space-y-2">
                        <div className="flex items-center gap-2 text-xs text-gray-600">
                          <Clock className="w-3 h-3" />
                          <span className="font-medium">Événements ({dayEvents.length})</span>
                        </div>
                        <div className="space-y-2 ml-4">
                          {dayEvents.map(event => (
                            <EventCard
                              key={event.id}
                              event={event}
                              onAddReference={onAddReference}
                              onOpenDetail={onOpenDetail}
                              onDelete={async () => {
                                if (!confirm('Supprimer cet événement ?')) return
                                try {
                                  await axios.delete(`/api/events/${event.id}`)
                                  loadWeekEvents()
                                } catch (error) {
                                  console.error('Erreur suppression événement:', error)
                                  alert('Erreur lors de la suppression')
                                }
                              }}
                              onFilterChange={onFilterChange}
                            />
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Tâches avec deadlines */}
                    {dayTasks.length > 0 && (
                      <div className="space-y-2">
                        <div className="flex items-center gap-2 text-xs text-gray-600">
                          <CheckSquare className="w-3 h-3" />
                          <span className="font-medium">Deadlines ({dayTasks.length})</span>
                        </div>
                        <div className="space-y-2 ml-4">
                          {dayTasks.map(task => (
                            <TaskCard
                              key={task.id}
                              task={task}
                              onUpdate={async (taskId, updates) => {
                                try {
                                  await axios.patch(`/api/tasks/${taskId}`, updates)
                                  loadWeekTasks()
                                } catch (error) {
                                  console.error('Erreur mise à jour tâche:', error)
                                  alert('Erreur lors de la mise à jour')
                                }
                              }}
                              onDelete={async (taskId) => {
                                if (!confirm('Supprimer cette tâche ?')) return
                                try {
                                  await axios.delete(`/api/tasks/${taskId}`)
                                  loadWeekTasks()
                                } catch (error) {
                                  console.error('Erreur suppression tâche:', error)
                                  alert('Erreur lors de la suppression')
                                }
                              }}
                              priorityColor="border-gray-200 bg-white"
                              onAddReference={onAddReference}
                              onOpenDetail={onOpenDetail}
                            />
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            )
          })
        )}

        {/* Message si aucun élément dans la semaine */}
        {!isLoading && allEvents.length === 0 && allTasks.length === 0 && (
          <div className="text-center text-gray-500 py-8">
            <CalendarIcon className="w-12 h-12 mx-auto mb-2 text-gray-300" />
            <p className="text-sm font-medium">Aucun événement ou tâche cette semaine</p>
            <p className="text-xs mt-1">
              {filter ? 'Essayez de retirer le filtre actif' : 'Créez votre premier événement ou ajoutez des deadlines à vos tâches'}
            </p>
          </div>
        )}
      </div>
    </div>
  )
}