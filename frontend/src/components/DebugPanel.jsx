import { useState, useEffect, useRef } from 'react'
import { Bug, X, Trash2, Download, Maximize2, Minimize2 } from 'lucide-react'
import ToolPlayground from './ToolPlayground'
import RealLLMToolsPlayground from './RealLLMToolsPlayground'

export default function DebugPanel({ isOpen, onClose, debugLogs, toolCalls, apiExchanges = [] }) {
  const [activeTab, setActiveTab] = useState('playground') // 'playground', 'llm-tools', 'tools', 'logs', ou 'api'
  const [selectedExchange, setSelectedExchange] = useState(null)
  const [isZoomed, setIsZoomed] = useState(false)
  const logsEndRef = useRef(null)

  const scrollToBottom = () => {
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    if (activeTab === 'logs') {
      scrollToBottom()
    }
  }, [debugLogs, activeTab])

  const handleClear = () => {
    if (confirm('Effacer tous les logs de debug ?')) {
      // Trigger callback to parent
      window.dispatchEvent(new CustomEvent('clearDebugLogs'))
    }
  }

  const handleExport = () => {
    let data
    if (activeTab === 'tools') {
      data = toolCalls
    } else if (activeTab === 'logs') {
      data = debugLogs
    } else {
      data = apiExchanges
    }
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `debug-${activeTab}-${Date.now()}.json`
    a.click()
    URL.revokeObjectURL(url)
  }

  if (!isOpen) return null

  return (
    <div className={`${isZoomed ? 'fixed inset-0 z-50' : 'fixed bottom-0 left-0 right-0'} bg-white border-t-2 border-gray-300 shadow-2xl`}>
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-2 bg-gray-900 text-white">
        <div className="flex items-center gap-3">
          <Bug className="w-5 h-5" />
          <h3 className="font-semibold">Zone de Debug</h3>
          
          {/* Tabs */}
          <div className="flex gap-2 ml-4">
            <button
              onClick={() => setActiveTab('playground')}
              className={`px-3 py-1 text-sm rounded ${
                activeTab === 'playground'
                  ? 'bg-primary text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              🎮 API Playground
            </button>
            <button
              onClick={() => setActiveTab('llm-tools')}
              className={`px-3 py-1 text-sm rounded ${
                activeTab === 'llm-tools'
                  ? 'bg-purple-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              🧠 LLM Tools
            </button>
            <button
              onClick={() => setActiveTab('tools')}
              className={`px-3 py-1 text-sm rounded ${
                activeTab === 'tools'
                  ? 'bg-primary text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              🔧 Tools ({toolCalls.length})
            </button>
            <button
              onClick={() => setActiveTab('logs')}
              className={`px-3 py-1 text-sm rounded ${
                activeTab === 'logs'
                  ? 'bg-primary text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              📝 Logs ({debugLogs.length})
            </button>
            <button
              onClick={() => setActiveTab('api')}
              className={`px-3 py-1 text-sm rounded ${
                activeTab === 'api'
                  ? 'bg-primary text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              🤖 Claude API ({apiExchanges.length})
            </button>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setIsZoomed(!isZoomed)}
            className="p-2 hover:bg-gray-800 rounded transition"
            title={isZoomed ? 'Réduire' : 'Agrandir'}
          >
            {isZoomed ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
          </button>
          <button
            onClick={handleClear}
            className="p-2 hover:bg-gray-800 rounded transition"
            title="Effacer"
          >
            <Trash2 className="w-4 h-4" />
          </button>
          <button
            onClick={handleExport}
            className="p-2 hover:bg-gray-800 rounded transition"
            title="Exporter"
          >
            <Download className="w-4 h-4" />
          </button>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-800 rounded transition"
            title="Fermer"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Content */}
      <div className={`${isZoomed ? 'h-[calc(100vh-80px)]' : 'h-64'} overflow-y-auto bg-gray-50 font-mono text-xs`}>
        {activeTab === 'playground' && (
          <ToolPlayground />
        )}
        
        {activeTab === 'llm-tools' && (
          <RealLLMToolsPlayground />
        )}
        
        {activeTab === 'tools' && (
          <div className="p-4 space-y-3">
            {toolCalls.length === 0 ? (
              <div className="text-center text-gray-500 py-8">
                Aucun appel de tool enregistré
              </div>
            ) : (
              toolCalls.map((call, index) => (
                <div
                  key={index}
                  className="bg-white border border-gray-300 rounded-lg p-3 shadow-sm"
                >
                  {/* Header */}
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <span className="px-2 py-0.5 bg-blue-100 text-blue-800 rounded font-semibold">
                        {call.tool_name}
                      </span>
                      <span className="text-gray-500">
                        {new Date(call.timestamp).toLocaleTimeString('fr-FR')}
                      </span>
                    </div>
                    <span
                      className={`px-2 py-0.5 rounded text-white font-semibold ${
                        call.success ? 'bg-green-500' : 'bg-red-500'
                      }`}
                    >
                      {call.success ? '✓ Succès' : '✗ Erreur'}
                    </span>
                  </div>

                  {/* Query */}
                  <div className="mb-2">
                    <div className="text-gray-700 font-semibold mb-1">📤 Paramètres:</div>
                    <pre className="bg-gray-100 p-2 rounded overflow-x-auto text-xs">
                      {JSON.stringify(call.params, null, 2)}
                    </pre>
                  </div>

                  {/* Response */}
                  <div>
                    <div className="text-gray-700 font-semibold mb-1">📥 Réponse:</div>
                    <pre className="bg-gray-100 p-2 rounded overflow-x-auto text-xs">
                      {JSON.stringify(call.result, null, 2)}
                    </pre>
                  </div>

                  {/* Duration */}
                  {call.duration && (
                    <div className="mt-2 text-gray-500 text-xs">
                      ⏱️ Durée: {call.duration}ms
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        )}

        {activeTab === 'logs' && (
          <div className="p-4 space-y-1">
            {debugLogs.length === 0 ? (
              <div className="text-center text-gray-500 py-8">
                Aucun log enregistré
              </div>
            ) : (
              debugLogs.map((log, index) => (
                <div
                  key={index}
                  className={`px-2 py-1 rounded ${
                    log.level === 'error'
                      ? 'bg-red-50 text-red-900'
                      : log.level === 'warning'
                      ? 'bg-yellow-50 text-yellow-900'
                      : log.level === 'info'
                      ? 'bg-blue-50 text-blue-900'
                      : 'bg-gray-100 text-gray-900'
                  }`}
                >
                  <span className="text-gray-500">
                    [{new Date(log.timestamp).toLocaleTimeString('fr-FR')}]
                  </span>{' '}
                  <span className="font-semibold uppercase">
                    [{log.level}]
                  </span>{' '}
                  <span>{log.message}</span>
                  {log.data && (
                    <pre className="mt-1 text-xs opacity-75">
                      {JSON.stringify(log.data, null, 2)}
                    </pre>
                  )}
                </div>
              ))
            )}
            <div ref={logsEndRef} />
          </div>
        )}

        {activeTab === 'api' && (
          <div className="p-4 space-y-3">
            {apiExchanges.length === 0 ? (
              <div className="text-center text-gray-500 py-8">
                Aucun échange API enregistré
              </div>
            ) : (
              <>
                {/* Total cost banner */}
                {(() => {
                  const totalCost = apiExchanges.reduce((sum, ex) => 
                    sum + (ex.response?.cost_usd || 0), 0
                  )
                  const totalTokens = apiExchanges.reduce((sum, ex) => 
                    sum + ((ex.response?.usage?.input_tokens || 0) + (ex.response?.usage?.output_tokens || 0)), 0
                  )
                  return totalCost > 0 && (
                    <div className="bg-green-50 border-2 border-green-300 rounded-lg p-3 mb-4">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-4">
                          <span className="text-sm font-semibold text-green-900">
                            💰 Coût total de la session
                          </span>
                          <span className="text-2xl font-bold text-green-700">
                            ${totalCost.toFixed(6)}
                          </span>
                        </div>
                        <div className="text-xs text-green-700">
                          🔤 {totalTokens.toLocaleString()} tokens total
                        </div>
                      </div>
                    </div>
                  )
                })()}
                
                {/* API Exchanges list */}
                {apiExchanges.map((exchange, index) => (
                <div
                  key={index}
                  className="bg-white border-2 border-purple-300 rounded-lg p-3 shadow-sm"
                >
                  {/* Header */}
                  <div className="flex items-center justify-between mb-3 pb-2 border-b border-purple-200">
                    <div className="flex items-center gap-2">
                      <span className={`px-3 py-1 rounded font-semibold ${
                        exchange.type === 'initial_call' 
                          ? 'bg-purple-100 text-purple-800' 
                          : 'bg-blue-100 text-blue-800'
                      }`}>
                        {exchange.type === 'initial_call' ? '📤 Appel initial' : '🔄 Appel avec résultats'}
                      </span>
                      <span className="text-gray-500">
                        {new Date(exchange.timestamp).toLocaleTimeString('fr-FR')}
                      </span>
                    </div>
                    <button
                      onClick={() => setSelectedExchange(selectedExchange === index ? null : index)}
                      className="px-3 py-1 bg-gray-100 hover:bg-gray-200 rounded text-sm transition"
                    >
                      {selectedExchange === index ? '➖ Réduire' : '➕ Détails'}
                    </button>
                  </div>

                  {/* Summary */}
                  <div className="space-y-2 text-xs">
                    <div className="flex gap-4 flex-wrap">
                      <span className="text-gray-600">
                        💬 Messages: <span className="font-semibold">{exchange.messages.length}</span>
                      </span>
                      <span className="text-gray-600">
                        🔧 Tools: <span className="font-semibold">{exchange.tools.length}</span>
                      </span>
                      {exchange.response?.usage && (
                        <span className="text-gray-600">
                          🔤 Tokens: <span className="font-semibold">
                            {exchange.response.usage.input_tokens + exchange.response.usage.output_tokens}
                          </span>
                        </span>
                      )}
                      {exchange.response?.cost_usd !== undefined && (
                        <span className="text-green-600 font-semibold">
                          💰 ${exchange.response.cost_usd.toFixed(6)}
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Detailed view */}
                  {selectedExchange === index && (
                    <div className="mt-3 pt-3 border-t border-purple-200 space-y-4">
                      {/* System Prompt */}
                      <div>
                        <div className="text-gray-700 font-semibold mb-1 flex items-center gap-2">
                          <span>📋 System Prompt:</span>
                        </div>
                        <pre className="bg-purple-50 p-2 rounded overflow-x-auto text-xs max-h-32 overflow-y-auto border border-purple-200">
                          {exchange.system_prompt}
                        </pre>
                      </div>

                      {/* Messages */}
                      <div>
                        <div className="text-gray-700 font-semibold mb-1">💬 Historique des messages ({exchange.messages.length}):</div>
                        <div className="space-y-2 max-h-64 overflow-y-auto">
                          {exchange.messages.map((msg, msgIdx) => (
                            <div key={msgIdx} className={`p-2 rounded border ${
                              msg.role === 'user' 
                                ? 'bg-blue-50 border-blue-200' 
                                : 'bg-green-50 border-green-200'
                            }`}>
                              <div className="font-semibold text-xs mb-1">
                                {msg.role === 'user' ? '👤 User' : '🤖 Assistant'}:
                              </div>
                              <pre className="text-xs whitespace-pre-wrap">
                                {typeof msg.content === 'string' 
                                  ? msg.content 
                                  : JSON.stringify(msg.content, null, 2)}
                              </pre>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Tools Available */}
                      <div>
                        <div className="text-gray-700 font-semibold mb-1">🔧 Tools disponibles ({exchange.tools.length}):</div>
                        <div className="bg-gray-50 p-2 rounded text-xs max-h-32 overflow-y-auto">
                          {exchange.tools.map((tool, toolIdx) => (
                            <div key={toolIdx} className="mb-1">
                              <span className="font-semibold">{tool.name}</span>
                              {tool.description && (
                                <span className="text-gray-600"> - {tool.description}</span>
                              )}
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Response */}
                      <div>
                        <div className="text-gray-700 font-semibold mb-1">📥 Réponse Claude:</div>
                        <div className="space-y-2">
                          <div className="flex gap-3 text-xs text-gray-600 flex-wrap">
                            <span>Model: <strong>{exchange.response.model}</strong></span>
                            <span>Stop: <strong>{exchange.response.stop_reason}</strong></span>
                            {exchange.response.usage && (
                              <>
                                <span>In: <strong>{exchange.response.usage.input_tokens}</strong></span>
                                <span>Out: <strong>{exchange.response.usage.output_tokens}</strong></span>
                                <span>Total: <strong>{exchange.response.usage.input_tokens + exchange.response.usage.output_tokens}</strong></span>
                              </>
                            )}
                            {exchange.response.cost_usd !== undefined && (
                              <span className="text-green-600 font-semibold">
                                Cost: <strong>${exchange.response.cost_usd.toFixed(6)}</strong>
                              </span>
                            )}
                          </div>
                          <div className="bg-green-50 p-2 rounded border border-green-200 max-h-48 overflow-y-auto">
                            {exchange.response.content.map((block, blockIdx) => (
                              <div key={blockIdx} className="mb-2">
                                {block.type === 'text' && (
                                  <div className="text-xs">
                                    <span className="font-semibold">💬 Texte:</span>
                                    <pre className="whitespace-pre-wrap mt-1">{block.text}</pre>
                                  </div>
                                )}
                                {block.type === 'tool_use' && (
                                  <div className="text-xs bg-blue-50 p-2 rounded border border-blue-200">
                                    <div className="font-semibold mb-1">🔧 Tool: {block.name}</div>
                                    <pre className="text-xs">{JSON.stringify(block.input, null, 2)}</pre>
                                  </div>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              ))}
              </>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

