import { useState, useEffect } from 'react'
import { Sparkles, Search, Filter } from 'lucide-react'
import axios from 'axios'
import TaskCard from './TaskCard'

export default function TasksPanel({ tasks, filter, contextReason, onTasksChange, onAddReference, onOpenDetail }) {
  const [mode, setMode] = useState('interactive') // 'interactive' or 'search'
  const [allTasks, setAllTasks] = useState([])
  const [searchedTasks, setSearchedTasks] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [statusFilter, setStatusFilter] = useState('all') // 'all', 'todo', 'in_progress', 'done'
  const [priorityFilter, setPriorityFilter] = useState('all') // 'all', 'urgent', 'high', 'normal', 'low'

  useEffect(() => {
    // Mettre à jour les tâches quand elles changent depuis la conversation
    if (tasks && tasks.length >= 0) {
      setAllTasks(tasks)
      
      // Si on est en mode search, mettre à jour aussi searchedTasks avec les nouvelles données
      if (mode === 'search') {
        setSearchedTasks(prevSearched => {
          // Pour chaque tâche de tasks, mettre à jour la version dans searchedTasks si elle existe
          return prevSearched.map(searchedTask => {
            const updatedTask = tasks.find(t => t.id === searchedTask.id)
            return updatedTask || searchedTask
          })
        })
      }
    }
  }, [tasks, mode])

  useEffect(() => {
    // Charger les tâches quand on passe en mode recherche ou quand le filtre change
    if (mode === 'search') {
      loadSearchTasks()
    }
  }, [mode, filter])

  const loadSearchTasks = async () => {
    setIsLoading(true)
    try {
      const params = { limit: 100 }
      
      // Ajouter les filtres contextuels si présents
      if (filter) {
        if (filter.type === 'project') {
          params.project_id = filter.id
        } else if (filter.type === 'person') {
          params.person_ids = filter.id
        } else if (filter.type === 'location') {
          params.location_id = filter.id
        }
      }
      
      const response = await axios.get('/api/tasks', { params })
      setSearchedTasks(response.data.tasks || [])
    } catch (error) {
      console.error('Erreur chargement tâches:', error)
      setSearchedTasks([])
    } finally {
      setIsLoading(false)
    }
  }


  const handleTaskUpdate = async (taskId, updates) => {
    try {
      await axios.patch(`/api/tasks/${taskId}`, updates)
      // Mettre à jour localement dans les deux listes
      setAllTasks(prev => 
        prev.map(t => t.id === taskId ? { ...t, ...updates } : t)
      )
      setSearchedTasks(prev => 
        prev.map(t => t.id === taskId ? { ...t, ...updates } : t)
      )
    } catch (error) {
      console.error('Erreur mise à jour tâche:', error)
    }
  }

  const handleTaskDelete = async (taskId) => {
    if (!confirm('Supprimer cette tâche ?')) return
    
    try {
      await axios.delete(`/api/tasks/${taskId}`)
      // Retirer localement des deux listes
      setAllTasks(prev => prev.filter(t => t.id !== taskId))
      setSearchedTasks(prev => prev.filter(t => t.id !== taskId))
    } catch (error) {
      console.error('Erreur suppression tâche:', error)
    }
  }

  // Filtrage pour le mode recherche
  const getFilteredSearchTasks = () => {
    let filtered = searchedTasks

    // Filtre par recherche textuelle
    if (searchQuery) {
      const query = searchQuery.toLowerCase()
      filtered = filtered.filter(task =>
        task.title?.toLowerCase().includes(query) ||
        task.description?.toLowerCase().includes(query)
      )
    }

    // Filtre par status
    if (statusFilter !== 'all') {
      filtered = filtered.filter(task => task.status === statusFilter)
    }

    // Filtre par priorité
    if (priorityFilter !== 'all') {
      filtered = filtered.filter(task => task.priority === priorityFilter)
    }

    return filtered
  }

  const displayTasks = mode === 'interactive' ? allTasks : getFilteredSearchTasks()

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'urgent':
        return 'bg-red-100 border-red-300'
      case 'high':
        return 'bg-orange-100 border-orange-300'
      case 'normal':
        return 'bg-yellow-100 border-yellow-300'
      case 'low':
        return 'bg-green-100 border-green-300'
      default:
        return 'bg-gray-100 border-gray-300'
    }
  }

  return (
    <div className="h-full flex flex-col overflow-hidden">
      {/* Header */}
      <div className="p-4 border-b border-gray-200 space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="font-semibold text-gray-900">📋 Tâches</h2>
          
          {/* Mode toggle */}
          <div className="flex gap-1 bg-gray-100 p-1 rounded-lg">
            <button
              onClick={() => setMode('interactive')}
              className={`flex items-center gap-1.5 px-3 py-1.5 text-xs rounded transition ${
                mode === 'interactive'
                  ? 'bg-white text-primary font-medium shadow-sm'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              <Sparkles className="w-3 h-3" />
              Interactif
            </button>
            <button
              onClick={() => setMode('search')}
              className={`flex items-center gap-1.5 px-3 py-1.5 text-xs rounded transition ${
                mode === 'search'
                  ? 'bg-white text-primary font-medium shadow-sm'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              <Search className="w-3 h-3" />
              Recherche
            </button>
          </div>
        </div>

        {/* Description selon le mode */}
        {mode === 'interactive' ? (
          <p className="text-xs text-gray-500">
            {contextReason || 'Les tâches mentionnées dans la conversation apparaissent ici'}
          </p>
        ) : (
          <>
            {/* Barre de recherche */}
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Rechercher une tâche..."
                className="w-full pl-10 pr-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              />
            </div>

            {/* Filtres */}
            <div className="flex gap-2">
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="flex-1 px-3 py-1.5 text-xs border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              >
                <option value="all">Tous les status</option>
                <option value="todo">À faire</option>
                <option value="in_progress">En cours</option>
                <option value="done">Terminé</option>
              </select>

              <select
                value={priorityFilter}
                onChange={(e) => setPriorityFilter(e.target.value)}
                className="flex-1 px-3 py-1.5 text-xs border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              >
                <option value="all">Toutes priorités</option>
                <option value="urgent">🔴 Urgent</option>
                <option value="high">🟠 Haute</option>
                <option value="normal">🟡 Normale</option>
                <option value="low">🟢 Basse</option>
              </select>
            </div>

            {/* Info sur le filtre contextuel */}
            {filter && (
              <div className="text-xs text-blue-600 flex items-center gap-1">
                <Filter className="w-3 h-3" />
                Filtré par: {filter.label}
              </div>
            )}
          </>
        )}
      </div>

      {/* Tasks grid */}
      <div className="flex-1 overflow-y-auto p-4">
        {isLoading ? (
          <div className="text-center text-gray-500 mt-8">
            <p className="text-sm">Chargement...</p>
          </div>
        ) : displayTasks.length === 0 ? (
          <div className="text-center text-gray-500 mt-8">
            <div className="flex flex-col items-center gap-2">
              {mode === 'interactive' ? (
                <>
                  <Sparkles className="w-12 h-12 text-gray-300" />
                  <p className="text-sm font-medium">Aucune tâche dans le contexte</p>
                  <p className="text-xs">
                    Posez une question sur vos tâches ou créez-en une nouvelle
                  </p>
                </>
              ) : (
                <>
                  <Search className="w-12 h-12 text-gray-300" />
                  <p className="text-sm font-medium">Aucune tâche trouvée</p>
                  <p className="text-xs">
                    Essayez d'ajuster vos filtres ou votre recherche
                  </p>
                </>
              )}
            </div>
          </div>
        ) : (
          <>
            {/* Compteur de résultats */}
            <div className="text-xs text-gray-500 mb-3">
              {displayTasks.length} tâche{displayTasks.length > 1 ? 's' : ''} affichée{displayTasks.length > 1 ? 's' : ''}
            </div>
            
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-3">
              {displayTasks.map((task) => (
                <TaskCard
                  key={task.id}
                  task={task}
                  onUpdate={handleTaskUpdate}
                  onDelete={handleTaskDelete}
                  priorityColor={getPriorityColor(task.priority)}
                  onAddReference={onAddReference}
                  onOpenDetail={onOpenDetail}
                />
              ))}
            </div>
          </>
        )}
      </div>

      {/* Footer */}
      {mode === 'interactive' && (
        <div className="p-4 border-t border-gray-200">
          <div className="text-xs text-gray-500 text-center">
            <p>💬 Les tâches s'affichent automatiquement selon le contexte</p>
          </div>
        </div>
      )}
    </div>
  )
}

