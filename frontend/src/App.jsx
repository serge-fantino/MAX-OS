import { useState, useEffect } from 'react'
import SettingsPanel from './components/SettingsPanel'
import ChatPanel from './components/ChatPanel'
import RightPanel from './components/RightPanel'
import DebugPanel from './components/DebugPanel'
import ObjectDetailPanel from './components/ObjectDetailPanel'
import { Bot, Bug } from 'lucide-react'

function App() {
  const [tasks, setTasks] = useState([])
  const [events, setEvents] = useState([])
  const [contextFilter, setContextFilter] = useState(null)
  const [contextReason, setContextReason] = useState('') // Raison du contexte (ex: "tâches du jour")
  const [contextReferences, setContextReferences] = useState([]) // Références contextuelles pour Claude
  const [debugOpen, setDebugOpen] = useState(false)
  const [debugLogs, setDebugLogs] = useState([])
  const [toolCalls, setToolCalls] = useState([])
  const [apiExchanges, setApiExchanges] = useState([])
  
  // État pour le panneau de détails
  const [detailPanelOpen, setDetailPanelOpen] = useState(false)
  const [detailObjectType, setDetailObjectType] = useState(null)
  const [detailObjectId, setDetailObjectId] = useState(null)

  // Clear logs on event
  useEffect(() => {
    const handleClear = () => {
      setDebugLogs([])
      setToolCalls([])
      setApiExchanges([])
    }
    window.addEventListener('clearDebugLogs', handleClear)
    return () => window.removeEventListener('clearDebugLogs', handleClear)
  }, [])

  // Callback quand une tâche/événement est créé/modifié via la conversation
  const handleUpdate = (responseData) => {
    // Mettre à jour les tâches
    if (responseData.tasks) {
      setTasks(responseData.tasks)
    }
    
    // Mettre à jour les événements
    if (responseData.events) {
      setEvents(responseData.events)
    }
    
    // Capturer la raison du contexte
    if (responseData.context_reason !== undefined) {
      setContextReason(responseData.context_reason)
    }
    
    // Capturer les logs de debug
    if (responseData) {
      // Ajouter les tool calls
      if (responseData.debug?.tool_calls) {
        setToolCalls(prev => [...prev, ...responseData.debug.tool_calls])
      }
      
      // Ajouter les logs
      if (responseData.debug?.logs) {
        setDebugLogs(prev => [...prev, ...responseData.debug.logs])
      }
      
      // Ajouter les échanges API
      if (responseData.debug?.api_exchanges) {
        setApiExchanges(prev => [...prev, ...responseData.debug.api_exchanges])
      }
    }
  }

  // Callback quand on clique sur un élément du contexte (projet, personne, lieu)
  const handleContextClick = (filter) => {
    setContextFilter(filter)
  }

  // Ajouter une référence au contexte conversationnel
  const handleAddReference = (reference) => {
    // Éviter les doublons
    const exists = contextReferences.some(
      ref => ref.type === reference.type && ref.id === reference.id
    )
    if (!exists) {
      setContextReferences(prev => [...prev, reference])
      addDebugLog('info', `Référence ajoutée au contexte: ${reference.type} "${reference.label}"`)
    }
  }

  // Retirer une référence du contexte
  const handleRemoveReference = (reference) => {
    setContextReferences(prev => 
      prev.filter(ref => !(ref.type === reference.type && ref.id === reference.id))
    )
    addDebugLog('info', `Référence retirée du contexte: ${reference.type} "${reference.label}"`)
  }

  // Ouvrir le panneau de détails
  const handleOpenDetail = (type, id) => {
    setDetailObjectType(type)
    setDetailObjectId(id)
    setDetailPanelOpen(true)
    addDebugLog('info', `Ouverture du détail: ${type} ${id}`)
  }

  // Fermer le panneau de détails
  const handleCloseDetail = () => {
    setDetailPanelOpen(false)
    setDetailObjectType(null)
    setDetailObjectId(null)
  }

  // Callback après sauvegarde
  const handleDetailSave = (savedObject) => {
    addDebugLog('info', `Objet sauvegardé: ${detailObjectType} ${savedObject.id}`)
    
    // Rafraîchir les données selon le type
    if (detailObjectType === 'task') {
      setTasks(prev => prev.map(t => t.id === savedObject.id ? savedObject : t))
    } else if (detailObjectType === 'event') {
      setEvents(prev => prev.map(e => e.id === savedObject.id ? savedObject : e))
    }
  }

  // Ajouter un log de debug
  const addDebugLog = (level, message, data = null) => {
    setDebugLogs(prev => [...prev, {
      timestamp: Date.now(),
      level,
      message,
      data
    }])
  }

  return (
    <div className="h-screen flex flex-col bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4 shadow-sm">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Bot className="w-8 h-8 text-primary" />
            <div>
              <h1 className="text-xl font-bold text-gray-900">
                Assistant Personnel
              </h1>
              <p className="text-sm text-gray-500">
                Propulsé par Claude Sonnet + Weaviate
              </p>
            </div>
          </div>

          {/* Debug toggle button */}
          <button
            onClick={() => setDebugOpen(!debugOpen)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg transition ${
              debugOpen
                ? 'bg-primary text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
            title="Zone de debug"
          >
            <Bug className="w-5 h-5" />
            <span className="text-sm font-medium">Debug</span>
            {(toolCalls.length > 0 || debugLogs.length > 0 || apiExchanges.length > 0) && (
              <span className="px-2 py-0.5 bg-red-500 text-white text-xs rounded-full">
                {toolCalls.length + debugLogs.length + apiExchanges.length}
              </span>
            )}
          </button>
        </div>
      </header>

      {/* Main content - 2 zones (le panneau de réglages est en position fixe) */}
      <main className="flex-1 flex gap-4 p-4 overflow-hidden">
        {/* Zone 1 : Conversation (50%) */}
        <div className="w-1/2 min-w-[400px]">
          <ChatPanel 
            onUpdate={handleUpdate}
            onDebugLog={addDebugLog}
            contextReferences={contextReferences}
            onRemoveReference={handleRemoveReference}
            onOpenDetail={handleOpenDetail}
          />
        </div>

        {/* Zone 2 : Panneau droit avec onglets (50%) */}
        <div className="w-1/2 min-w-[400px]">
          <RightPanel 
            tasks={tasks}
            events={events}
            filter={contextFilter}
            contextReason={contextReason}
            onTasksChange={setTasks}
            onEventsChange={setEvents}
            onFilterChange={handleContextClick}
            onAddReference={handleAddReference}
            onOpenDetail={handleOpenDetail}
          />
        </div>
      </main>

      {/* Panneau de réglages en position fixe (overlay) */}
      <SettingsPanel />

      {/* Debug Panel */}
      <DebugPanel
        isOpen={debugOpen}
        onClose={() => setDebugOpen(false)}
        debugLogs={debugLogs}
        toolCalls={toolCalls}
        apiExchanges={apiExchanges}
      />

      {/* Object Detail Panel */}
      <ObjectDetailPanel
        isOpen={detailPanelOpen}
        onClose={handleCloseDetail}
        objectType={detailObjectType}
        objectId={detailObjectId}
        onSave={handleDetailSave}
      />
    </div>
  )
}

export default App

