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
    { id: 'update_task', label: 'Update Task', endpoint: '/api/tasks/{task_id}', method: 'PATCH' },
    { id: 'create_task', label: 'Create Task', endpoint: '/api/tasks', method: 'POST' },
    { id: 'get_task', label: 'Get Task', endpoint: '/api/tasks/{task_id}', method: 'GET' },
    { id: 'update_event', label: 'Update Event', endpoint: '/api/events/{event_id}', method: 'PATCH' },
    { id: 'create_project', label: 'Create Project', endpoint: '/api/projects', method: 'POST' },
    { id: 'create_person', label: 'Create Person', endpoint: '/api/people', method: 'POST' },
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
      }
      
      let response
      const startTime = Date.now()
      
      if (tool.method === 'GET') {
        response = await axios.get(url)
      } else if (tool.method === 'POST') {
        response = await axios.post(url, data)
      } else if (tool.method === 'PATCH') {
        response = await axios.patch(url, data)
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
    update_task: `{
  "task_id": "YOUR_TASK_ID",
  "updates": {
    "person_ids": ["PERSON_ID_1"],
    "project_id": "PROJECT_ID",
    "location_id": "LOCATION_ID"
  }
}`,
    create_task: `{
  "title": "Test task",
  "description": "Description",
  "priority": "normal",
  "status": "todo",
  "person_ids": ["PERSON_ID"],
  "project_id": "PROJECT_ID"
}`,
    get_task: `{
  "task_id": "YOUR_TASK_ID"
}`,
    create_project: `{
  "name": "Test Project",
  "description": "A test project",
  "status": "active"
}`,
    create_person: `{
  "name": "John Doe",
  "email": "john@example.com",
  "role": "Developer"
}`
  }

  return (
    <div className="h-full flex flex-col bg-gray-50">
      {/* Header */}
      <div className="p-4 bg-white border-b border-gray-200">
        <h2 className="text-lg font-semibold text-gray-900">🔧 Tool Playground</h2>
        <p className="text-sm text-gray-500 mt-1">Testez les outils directement sans passer par le LLM</p>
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
            {tools.map(tool => (
              <option key={tool.id} value={tool.id}>
                {tool.method} {tool.endpoint} - {tool.label}
              </option>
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
            
            <pre className="bg-white p-3 rounded border border-gray-200 overflow-x-auto text-xs">
              {JSON.stringify(result.data || result.error, null, 2)}
            </pre>
          </div>
        )}
      </div>
    </div>
  )
}
