import { useState } from 'react'
import { Play, Copy, CheckCircle } from 'lucide-react'
import axios from 'axios'

export default function ToolPlayground() {
  const [selectedTool, setSelectedTool] = useState('update_task')
  const [params, setParams] = useState(`{
  "task_id": "6aeef91c-8f79-493c-b900-a6b08402f882",
  "updates": {
    "person_ids": ["9d7ae48d-14e0-43f0-99a8-e553790a3780"]
  }
}`)
  const [result, setResult] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [copied, setCopied] = useState(false)

  const tools = [
    // Tasks
    { id: 'create_task', label: 'Create Task', endpoint: '/api/tasks', method: 'POST', category: 'Tasks' },
    { id: 'get_task', label: 'Get Task', endpoint: '/api/tasks/{task_id}', method: 'GET', category: 'Tasks' },
    { id: 'update_task', label: 'Update Task', endpoint: '/api/tasks/{task_id}', method: 'PATCH', category: 'Tasks' },
    { id: 'delete_task', label: 'Delete Task', endpoint: '/api/tasks/{task_id}', method: 'DELETE', category: 'Tasks' },
    { id: 'search_tasks', label: 'Search Tasks', endpoint: '/api/tasks', method: 'GET', category: 'Tasks' },
    
    // Events
    { id: 'get_event', label: 'Get Event', endpoint: '/api/events/{event_id}', method: 'GET', category: 'Events' },
    { id: 'update_event', label: 'Update Event', endpoint: '/api/events/{event_id}', method: 'PATCH', category: 'Events' },
    { id: 'delete_event', label: 'Delete Event', endpoint: '/api/events/{event_id}', method: 'DELETE', category: 'Events' },
    { id: 'search_events', label: 'Search Events', endpoint: '/api/events', method: 'GET', category: 'Events' },
    
    // Projects
    { id: 'create_project', label: 'Create Project', endpoint: '/api/projects', method: 'POST', category: 'Projects' },
    { id: 'get_project', label: 'Get Project', endpoint: '/api/projects/{project_id}', method: 'GET', category: 'Projects' },
    { id: 'update_project', label: 'Update Project', endpoint: '/api/projects/{project_id}', method: 'PATCH', category: 'Projects' },
    { id: 'delete_project', label: 'Delete Project', endpoint: '/api/projects/{project_id}', method: 'DELETE', category: 'Projects' },
    { id: 'search_projects', label: 'Search Projects', endpoint: '/api/projects', method: 'GET', category: 'Projects' },
    
    // People
    { id: 'create_person', label: 'Create Person', endpoint: '/api/people', method: 'POST', category: 'People' },
    { id: 'get_person', label: 'Get Person', endpoint: '/api/people/{person_id}', method: 'GET', category: 'People' },
    { id: 'update_person', label: 'Update Person', endpoint: '/api/people/{person_id}', method: 'PATCH', category: 'People' },
    { id: 'delete_person', label: 'Delete Person', endpoint: '/api/people/{person_id}', method: 'DELETE', category: 'People' },
    { id: 'search_people', label: 'Search People', endpoint: '/api/people', method: 'GET', category: 'People' },
    
    // Locations
    { id: 'create_location', label: 'Create Location', endpoint: '/api/locations', method: 'POST', category: 'Locations' },
    { id: 'get_location', label: 'Get Location', endpoint: '/api/locations/{location_id}', method: 'GET', category: 'Locations' },
    { id: 'update_location', label: 'Update Location', endpoint: '/api/locations/{location_id}', method: 'PATCH', category: 'Locations' },
    { id: 'delete_location', label: 'Delete Location', endpoint: '/api/locations/{location_id}', method: 'DELETE', category: 'Locations' },
    { id: 'search_locations', label: 'Search Locations', endpoint: '/api/locations', method: 'GET', category: 'Locations' },
    
    // Conversations
    { id: 'get_conversations', label: 'Get Conversations', endpoint: '/api/conversations', method: 'GET', category: 'Conversations' },
    
    // Context
    { id: 'set_context_tasks', label: 'Set Context Tasks', endpoint: '/api/chat', method: 'POST', category: 'Context' },
  ]

  const handleExecute = async () => {
    setIsLoading(true)
    setResult(null)
    try {
      const parsedParams = JSON.parse(params)
      const tool = tools.find(t => t.id === selectedTool)
      
      let url = tool.endpoint
      let data = parsedParams
      
      // Remplacer les paramètres d'URL
      if (url.includes('{task_id}')) {
        url = url.replace('{task_id}', parsedParams.task_id)
        data = parsedParams.updates || parsedParams
      } else if (url.includes('{event_id}')) {
        url = url.replace('{event_id}', parsedParams.event_id)
        data = parsedParams.updates || parsedParams
      } else if (url.includes('{project_id}')) {
        url = url.replace('{project_id}', parsedParams.project_id)
        data = parsedParams.updates || parsedParams
      } else if (url.includes('{person_id}')) {
        url = url.replace('{person_id}', parsedParams.person_id)
        data = parsedParams.updates || parsedParams
      } else if (url.includes('{location_id}')) {
        url = url.replace('{location_id}', parsedParams.location_id)
        data = parsedParams.updates || parsedParams
      }
      
      // Pour les requêtes GET avec paramètres de recherche
      if (tool.method === 'GET' && tool.id.includes('search')) {
        const queryParams = new URLSearchParams()
        Object.keys(parsedParams).forEach(key => {
          if (parsedParams[key] !== null && parsedParams[key] !== undefined && parsedParams[key] !== '') {
            if (Array.isArray(parsedParams[key])) {
              queryParams.append(key, parsedParams[key].join(','))
            } else {
              queryParams.append(key, parsedParams[key])
            }
          }
        })
        if (queryParams.toString()) {
          url += '?' + queryParams.toString()
        }
        data = null
      }
      
      let response
      const startTime = Date.now()
      
      if (tool.method === 'GET') {
        response = await axios.get(url)
      } else if (tool.method === 'POST') {
        response = await axios.post(url, data)
      } else if (tool.method === 'PATCH') {
        response = await axios.patch(url, data)
      } else if (tool.method === 'DELETE') {
        response = await axios.delete(url)
      }
      
      const endTime = Date.now()
      
      setResult({
        success: true,
        data: response.data,
        duration: endTime - startTime,
        status: response.status
      })
    } catch (error) {
      setResult({
        success: false,
        error: error.response?.data?.detail || error.message,
        status: error.response?.status
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleCopy = (text) => {
    navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const examples = {
    // Tasks
    create_task: `{
  "title": "Nouvelle tâche",
  "description": "Description de la tâche",
  "priority": "normal",
  "status": "todo",
  "person_ids": ["PERSON_ID"],
  "project_id": "PROJECT_ID",
  "location_id": "LOCATION_ID",
  "tags": ["tag1", "tag2"]
}`,
    get_task: `{
  "task_id": "YOUR_TASK_ID"
}`,
    update_task: `{
  "task_id": "YOUR_TASK_ID",
  "updates": {
    "title": "Titre modifié",
    "status": "done",
    "person_ids": ["PERSON_ID_1", "PERSON_ID_2"],
    "project_id": "PROJECT_ID",
    "location_id": "LOCATION_ID"
  }
}`,
    delete_task: `{
  "task_id": "YOUR_TASK_ID"
}`,
    search_tasks: `{
  "query": "recherche",
  "status": "todo",
  "priority": "high",
  "project_id": "PROJECT_ID",
  "person_id": "PERSON_ID",
  "location_id": "LOCATION_ID",
  "limit": 50
}`,

    // Events
    get_event: `{
  "event_id": "YOUR_EVENT_ID"
}`,
    update_event: `{
  "event_id": "YOUR_EVENT_ID",
  "updates": {
    "title": "Événement modifié",
    "status": "confirmed",
    "participants": ["PERSON_ID_1", "PERSON_ID_2"],
    "project_id": "PROJECT_ID",
    "location_id": "LOCATION_ID"
  }
}`,
    delete_event: `{
  "event_id": "YOUR_EVENT_ID"
}`,
    search_events: `{
  "query": "meeting",
  "event_type": "meeting",
  "status": "confirmed",
  "start_date_from": "2025-01-01T00:00:00Z",
  "start_date_to": "2025-12-31T23:59:59Z",
  "project_id": "PROJECT_ID",
  "location_id": "LOCATION_ID",
  "limit": 50
}`,

    // Projects
    create_project: `{
  "name": "Nouveau projet",
  "description": "Description du projet",
  "status": "active",
  "start_date": "2025-01-01",
  "end_date": "2025-12-31",
  "tags": ["tag1", "tag2"]
}`,
    get_project: `{
  "project_id": "YOUR_PROJECT_ID"
}`,
    update_project: `{
  "project_id": "YOUR_PROJECT_ID",
  "updates": {
    "name": "Projet modifié",
    "status": "completed",
    "description": "Nouvelle description"
  }
}`,
    delete_project: `{
  "project_id": "YOUR_PROJECT_ID"
}`,
    search_projects: `{
  "status": "active",
  "limit": 50
}`,

    // People
    create_person: `{
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+33123456789",
  "role": "Developer",
  "company": "Acme Corp",
  "notes": "Notes sur la personne",
  "tags": ["dev", "frontend"]
}`,
    get_person: `{
  "person_id": "YOUR_PERSON_ID"
}`,
    update_person: `{
  "person_id": "YOUR_PERSON_ID",
  "updates": {
    "name": "John Smith",
    "email": "john.smith@example.com",
    "role": "Senior Developer"
  }
}`,
    delete_person: `{
  "person_id": "YOUR_PERSON_ID"
}`,
    search_people: `{
  "limit": 50
}`,

    // Locations
    create_location: `{
  "name": "Bureau Paris",
  "address": "123 Rue de la Paix",
  "city": "Paris",
  "country": "France",
  "is_favorite": true,
  "notes": "Bureau principal",
  "tags": ["bureau", "paris"]
}`,
    get_location: `{
  "location_id": "YOUR_LOCATION_ID"
}`,
    update_location: `{
  "location_id": "YOUR_LOCATION_ID",
  "updates": {
    "name": "Bureau Paris Centre",
    "is_favorite": false
  }
}`,
    delete_location: `{
  "location_id": "YOUR_LOCATION_ID"
}`,
    search_locations: `{
  "is_favorite": true,
  "limit": 50
}`,

    // Conversations
    get_conversations: `{
  "limit": 20
}`,

    // Context
    set_context_tasks: `{
  "message": "set_context_tasks",
  "context": "",
  "references": []
}`
  }

  // Grouper les outils par catégorie
  const toolsByCategory = tools.reduce((acc, tool) => {
    if (!acc[tool.category]) {
      acc[tool.category] = []
    }
    acc[tool.category].push(tool)
    return acc
  }, {})

  return (
    <div className="h-full flex flex-col bg-gray-50">
      {/* Header */}
      <div className="p-4 bg-white border-b border-gray-200">
        <h2 className="text-lg font-semibold text-gray-900">🔧 Tool Playground</h2>
        <p className="text-sm text-gray-500 mt-1">Testez toutes les opérations API directement</p>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {/* Tool Selector */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">Outil</label>
          <select
            value={selectedTool}
            onChange={(e) => {
              setSelectedTool(e.target.value)
              setParams(examples[e.target.value] || '')
              setResult(null)
            }}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
          >
            {Object.entries(toolsByCategory).map(([category, categoryTools]) => (
              <optgroup key={category} label={category}>
                {categoryTools.map(tool => (
                  <option key={tool.id} value={tool.id}>
                    {tool.method} {tool.endpoint} - {tool.label}
                  </option>
                ))}
              </optgroup>
            ))}
          </select>
        </div>

        {/* Parameters */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">Paramètres (JSON)</label>
          <textarea
            value={params}
            onChange={(e) => setParams(e.target.value)}
            rows={10}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg font-mono text-sm focus:ring-2 focus:ring-blue-500"
            placeholder="Entrez les paramètres JSON"
          />
        </div>

        {/* Execute Button */}
        <button
          onClick={handleExecute}
          disabled={isLoading}
          className="w-full py-2 px-4 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
        >
          <Play className="w-4 h-4" />
          {isLoading ? 'Exécution...' : 'Exécuter'}
        </button>

        {/* Result */}
        {result && (
          <div className={`p-4 rounded-lg border-2 ${
            result.success ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'
          }`}>
            <div className="flex items-center justify-between mb-2">
              <h3 className={`font-semibold ${
                result.success ? 'text-green-900' : 'text-red-900'
              }`}>
                {result.success ? '✅ Succès' : '❌ Erreur'}
                {result.status && ` (${result.status})`}
                {result.duration && ` - ${result.duration}ms`}
              </h3>
              <button
                onClick={() => handleCopy(JSON.stringify(result.data || result.error, null, 2))}
                className="p-1 hover:bg-white rounded transition"
                title="Copier"
              >
                {copied ? <CheckCircle className="w-4 h-4 text-green-600" /> : <Copy className="w-4 h-4" />}
              </button>
            </div>
            
            <pre className="bg-white p-3 rounded border border-gray-200 overflow-x-auto text-xs max-h-48">
              {JSON.stringify(result.data || result.error, null, 2)}
            </pre>
          </div>
        )}
      </div>
    </div>
  )
}