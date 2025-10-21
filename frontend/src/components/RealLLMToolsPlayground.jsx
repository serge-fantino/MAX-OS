import { useState } from 'react'
import { Play, Copy, CheckCircle, Brain, Zap } from 'lucide-react'
import axios from 'axios'

export default function RealLLMToolsPlayground() {
  const [selectedTool, setSelectedTool] = useState('search_tasks')
  const [params, setParams] = useState(`{
  "query": "tâches urgentes",
  "status": "todo",
  "limit": 10
}`)
  const [result, setResult] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [copied, setCopied] = useState(false)

  // Tools du LLM (implémentations côté backend)
  const llmTools = [
    // Task Tools
    { 
      id: 'create_task', 
      label: 'Create Task', 
      description: 'Créer une nouvelle tâche',
      category: 'Tasks',
      example: `{
  "title": "Réviser le rapport",
  "description": "Finaliser le rapport trimestriel",
  "status": "todo",
  "priority": "high",
  "due_date": "2024-01-15T10:00:00Z",
  "project_id": "proj-123",
  "person_ids": ["person-456"],
  "location": "Bureau",
  "tags": ["urgent", "rapport"]
}`
    },
    { 
      id: 'search_tasks', 
      label: 'Search Tasks', 
      description: 'Rechercher des tâches',
      category: 'Tasks',
      example: `{
  "query": "tâches urgentes",
  "status": "todo",
  "priority": "high",
  "limit": 10
}`
    },
    { 
      id: 'update_task', 
      label: 'Update Task', 
      description: 'Modifier une tâche existante',
      category: 'Tasks',
      example: `{
  "task_id": "task-123",
  "updates": {
    "status": "in_progress",
    "person_ids": ["person-456", "person-789"]
  }
}`
    },
    { 
      id: 'delete_task', 
      label: 'Delete Task', 
      description: 'Supprimer une tâche',
      category: 'Tasks',
      example: `{
  "task_id": "task-123"
}`
    },

    // Event Tools
    { 
      id: 'create_event', 
      label: 'Create Event', 
      description: 'Créer un nouvel événement',
      category: 'Events',
      example: `{
  "title": "Réunion équipe",
  "description": "Point hebdomadaire",
  "start_date": "2024-01-15T14:00:00Z",
  "duration_minutes": 60,
  "event_type": "meeting",
  "location": "Salle de conférence",
  "project_id": "proj-123",
  "person_ids": ["person-456", "person-789"]
}`
    },
    { 
      id: 'search_events', 
      label: 'Search Events', 
      description: 'Rechercher des événements',
      category: 'Events',
      example: `{
  "query": "réunions cette semaine",
  "event_type": "meeting",
  "start_date_from": "2024-01-15T00:00:00Z",
  "start_date_to": "2024-01-21T23:59:59Z",
  "limit": 20
}`
    },
    { 
      id: 'update_event', 
      label: 'Update Event', 
      description: 'Modifier un événement',
      category: 'Events',
      example: `{
  "event_id": "event-123",
  "updates": {
    "duration_minutes": 90,
    "location": "Nouvelle salle"
  }
}`
    },
    { 
      id: 'delete_event', 
      label: 'Delete Event', 
      description: 'Supprimer un événement',
      category: 'Events',
      example: `{
  "event_id": "event-123"
}`
    },

    // Project Tools
    { 
      id: 'create_project', 
      label: 'Create Project', 
      description: 'Créer un nouveau projet',
      category: 'Projects',
      example: `{
  "name": "Refonte Site Web",
  "description": "Modernisation complète du site",
  "status": "active",
  "start_date": "2024-01-15T00:00:00Z",
  "end_date": "2024-06-30T23:59:59Z",
  "tags": ["web", "refonte"]
}`
    },
    { 
      id: 'search_projects', 
      label: 'Search Projects', 
      description: 'Rechercher des projets',
      category: 'Projects',
      example: `{
  "query": "projets web",
  "status": "active",
  "limit": 10
}`
    },
    { 
      id: 'update_project', 
      label: 'Update Project', 
      description: 'Modifier un projet',
      category: 'Projects',
      example: `{
  "project_id": "proj-123",
  "updates": {
    "status": "completed",
    "end_date": "2024-01-20T23:59:59Z"
  }
}`
    },
    { 
      id: 'delete_project', 
      label: 'Delete Project', 
      description: 'Supprimer un projet',
      category: 'Projects',
      example: `{
  "project_id": "proj-123"
}`
    },

    // Person Tools
    { 
      id: 'create_person', 
      label: 'Create Person', 
      description: 'Créer une nouvelle personne',
      category: 'People',
      example: `{
  "name": "Marie Dupont",
  "email": "marie.dupont@example.com",
  "phone": "+33 1 23 45 67 89",
  "role": "Développeuse",
  "tags": ["dev", "frontend"]
}`
    },
    { 
      id: 'search_people', 
      label: 'Search People', 
      description: 'Rechercher des personnes',
      category: 'People',
      example: `{
  "query": "développeurs",
  "role": "Développeur",
  "limit": 10
}`
    },
    { 
      id: 'update_person', 
      label: 'Update Person', 
      description: 'Modifier une personne',
      category: 'People',
      example: `{
  "person_id": "person-123",
  "updates": {
    "phone": "+33 1 23 45 67 90",
    "role": "Lead Développeuse"
  }
}`
    },
    { 
      id: 'delete_person', 
      label: 'Delete Person', 
      description: 'Supprimer une personne',
      category: 'People',
      example: `{
  "person_id": "person-123"
}`
    },

    // Location Tools
    { 
      id: 'create_location', 
      label: 'Create Location', 
      description: 'Créer un nouveau lieu',
      category: 'Locations',
      example: `{
  "name": "Salle de conférence A",
  "address": "123 Rue de la Paix, Paris",
  "type": "meeting_room",
  "capacity": 12,
  "tags": ["réunion", "présentation"]
}`
    },
    { 
      id: 'search_locations', 
      label: 'Search Locations', 
      description: 'Rechercher des lieux',
      category: 'Locations',
      example: `{
  "query": "salles de réunion",
  "type": "meeting_room",
  "capacity_min": 10,
  "limit": 10
}`
    },
    { 
      id: 'update_location', 
      label: 'Update Location', 
      description: 'Modifier un lieu',
      category: 'Locations',
      example: `{
  "location_id": "loc-123",
  "updates": {
    "capacity": 15,
    "tags": ["réunion", "présentation", "grande"]
  }
}`
    },
    { 
      id: 'delete_location', 
      label: 'Delete Location', 
      description: 'Supprimer un lieu',
      category: 'Locations',
      example: `{
  "location_id": "loc-123"
}`
    },

    // System Tools
    { 
      id: 'get_current_datetime', 
      label: 'Get Current DateTime', 
      description: 'Obtenir la date et heure actuelle',
      category: 'System',
      example: `{}`
    },
    { 
      id: 'check_conflicts', 
      label: 'Check Conflicts', 
      description: 'Vérifier les conflits de planning',
      category: 'System',
      example: `{
  "start_date": "2024-01-15T14:00:00Z",
  "duration_minutes": 60,
  "location": "Salle A",
  "person_ids": ["person-123"]
}`
    },
    { 
      id: 'set_context_tasks', 
      label: 'Set Context Tasks', 
      description: 'Définir les tâches à afficher',
      category: 'System',
      example: `{
  "task_ids": ["task-123", "task-456"],
  "reason": "Tâches urgentes pour cette semaine"
}`
    },
    { 
      id: 'get_conversations', 
      label: 'Get Conversations', 
      description: 'Récupérer l\'historique des conversations',
      category: 'System',
      example: `{
  "limit": 10
}`
    },
    // Mindmap Tools
    { 
      id: 'create_mindmap', 
      label: 'Create Mindmap', 
      description: 'Créer une nouvelle mindmap',
      category: 'Mindmaps',
      example: `{
  "title": "Planification Q4",
  "description": "Vue d'ensemble des projets",
  "mindmap_data": {
    "nodes": [
      {
        "id": "node_1",
        "label": "Projet Refonte",
        "type": "project",
        "position": {"x": 0, "y": 0},
        "color": "#FF5733",
        "size": 25
      }
    ],
    "links": []
  }
}`
    },
    { 
      id: 'search_mindmaps', 
      label: 'Search Mindmaps', 
      description: 'Rechercher des mindmaps',
      category: 'Mindmaps',
      example: `{
  "query": "planification",
  "limit": 10
}`
    },
    { 
      id: 'get_mindmap', 
      label: 'Get Mindmap', 
      description: 'Récupérer une mindmap spécifique',
      category: 'Mindmaps',
      example: `{
  "mindmap_id": "73fa1314-3973-4aee-8804-46b7c13fdc83"
}`
    },
    { 
      id: 'update_mindmap', 
      label: 'Update Mindmap', 
      description: 'Mettre à jour une mindmap',
      category: 'Mindmaps',
      example: `{
  "mindmap_id": "73fa1314-3973-4aee-8804-46b7c13fdc83",
  "updates": {
    "title": "Nouveau titre",
    "mindmap_data": {
      "nodes": [...],
      "links": [...]
    }
  }
}`
    },
    { 
      id: 'delete_mindmap', 
      label: 'Delete Mindmap', 
      description: 'Supprimer une mindmap',
      category: 'Mindmaps',
      example: `{
  "mindmap_id": "73fa1314-3973-4aee-8804-46b7c13fdc83"
}`
    }
  ]

  const categories = [...new Set(llmTools.map(tool => tool.category))]

  const handleToolSelect = (toolId) => {
    const tool = llmTools.find(t => t.id === toolId)
    if (tool) {
      setSelectedTool(toolId)
      setParams(tool.example)
      setResult(null)
    }
  }

  const executeTool = async () => {
    setIsLoading(true)
    setResult(null)
    
    try {
      // ✨ NOUVEAU : Appel direct des tools du backend
      const response = await axios.post('/api/tools/execute', {
        tool_name: selectedTool,
        tool_input: JSON.parse(params)
      })
      
      setResult({
        success: true,
        data: response.data,
        tool_used: selectedTool,
        timestamp: new Date().toISOString()
      })
    } catch (error) {
      setResult({
        success: false,
        error: error.response?.data?.detail || error.message,
        tool_used: selectedTool,
        timestamp: new Date().toISOString()
      })
    } finally {
      setIsLoading(false)
    }
  }

  const copyToClipboard = async (text) => {
    try {
      await navigator.clipboard.writeText(text)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (err) {
      console.error('Erreur copie:', err)
    }
  }

  const selectedToolData = llmTools.find(t => t.id === selectedTool)

  return (
    <div className="h-full flex flex-col bg-gray-50">
      {/* Header */}
      <div className="p-4 border-b border-gray-200 bg-white">
        <div className="flex items-center gap-2 mb-2">
          <Brain className="w-5 h-5 text-purple-600" />
          <h3 className="font-semibold text-gray-900">🧠 Vrai LLM Tools Playground</h3>
        </div>
        <p className="text-sm text-gray-600">
          Appels directs aux tools du backend (comme Claude le fait)
        </p>
      </div>

      <div className="flex-1 flex overflow-hidden">
        {/* Sidebar - Sélection des tools */}
        <div className="w-80 bg-white border-r border-gray-200 overflow-y-auto">
          <div className="p-4">
            <h4 className="font-medium text-gray-900 mb-3">Tools Disponibles</h4>
            
            {categories.map(category => (
              <div key={category} className="mb-4">
                <h5 className="text-sm font-medium text-gray-700 mb-2 flex items-center gap-1">
                  <Zap className="w-3 h-3" />
                  {category}
                </h5>
                <div className="space-y-1">
                  {llmTools
                    .filter(tool => tool.category === category)
                    .map(tool => (
                      <button
                        key={tool.id}
                        onClick={() => handleToolSelect(tool.id)}
                        className={`w-full text-left p-2 rounded-lg text-sm transition-colors ${
                          selectedTool === tool.id
                            ? 'bg-purple-100 text-purple-900 border border-purple-200'
                            : 'hover:bg-gray-100 text-gray-700'
                        }`}
                      >
                        <div className="font-medium">{tool.label}</div>
                        <div className="text-xs text-gray-500 mt-0.5">
                          {tool.description}
                        </div>
                      </button>
                    ))}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Main Content */}
        <div className="flex-1 flex flex-col">
          {/* Tool Details */}
          <div className="p-4 border-b border-gray-200 bg-white">
            <div className="flex items-center justify-between mb-2">
              <h4 className="font-medium text-gray-900">
                {selectedToolData?.label}
              </h4>
              <span className="text-xs px-2 py-1 bg-purple-100 text-purple-700 rounded-full">
                {selectedToolData?.category}
              </span>
            </div>
            <p className="text-sm text-gray-600 mb-3">
              {selectedToolData?.description}
            </p>
          </div>

          {/* Parameters */}
          <div className="flex-1 p-4">
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Paramètres JSON
              </label>
              <textarea
                value={params}
                onChange={(e) => setParams(e.target.value)}
                className="w-full h-32 p-3 border border-gray-300 rounded-lg font-mono text-sm focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                placeholder="Entrez les paramètres JSON..."
              />
            </div>

            {/* Execute Button */}
            <div className="flex items-center gap-3 mb-4">
              <button
                onClick={executeTool}
                disabled={isLoading}
                className="flex items-center gap-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Play className="w-4 h-4" />
                {isLoading ? 'Exécution...' : 'Exécuter Tool Directement'}
              </button>
              
              <button
                onClick={() => copyToClipboard(params)}
                className="flex items-center gap-2 px-3 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
              >
                {copied ? <CheckCircle className="w-4 h-4 text-green-600" /> : <Copy className="w-4 h-4" />}
                {copied ? 'Copié!' : 'Copier'}
              </button>
            </div>

            {/* Result */}
            {result && (
              <div className="space-y-3">
                <h5 className="font-medium text-gray-900">Résultat</h5>
                <div className={`p-4 rounded-lg border ${
                  result.success 
                    ? 'bg-green-50 border-green-200' 
                    : 'bg-red-50 border-red-200'
                }`}>
                  <div className="flex items-center justify-between mb-2">
                    <span className={`text-sm font-medium ${
                      result.success ? 'text-green-800' : 'text-red-800'
                    }`}>
                      {result.success ? '✅ Succès' : '❌ Erreur'}
                    </span>
                    <span className="text-xs text-gray-500">
                      {new Date(result.timestamp).toLocaleTimeString()}
                    </span>
                  </div>
                  
                  <pre className="text-sm overflow-auto max-h-64 bg-white p-3 rounded border">
                    {JSON.stringify(result.data || result.error, null, 2)}
                  </pre>
                  
                  <button
                    onClick={() => copyToClipboard(JSON.stringify(result, null, 2))}
                    className="mt-2 flex items-center gap-1 text-xs text-gray-600 hover:text-gray-800"
                  >
                    <Copy className="w-3 h-3" />
                    Copier le résultat
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
