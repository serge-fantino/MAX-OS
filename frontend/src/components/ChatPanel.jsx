import { useState, useRef, useEffect } from 'react'
import { Send, Loader2 } from 'lucide-react'
import axios from 'axios'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import ContextReferences from './ContextReferences'

export default function ChatPanel({ onUpdate, onDebugLog, contextReferences, onRemoveReference }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [isLoadingHistory, setIsLoadingHistory] = useState(true)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  // Charger l'historique des conversations au montage
  useEffect(() => {
    const loadHistory = async () => {
      try {
        const response = await axios.get('/api/conversations?limit=50')
        const conversations = response.data.conversations || []
        
        // Transformer les conversations en messages
        const loadedMessages = []
        conversations.reverse().forEach((conv) => {
          loadedMessages.push({
            id: `${conv.id}-user`,
            role: 'user',
            content: conv.user_message,
            timestamp: new Date(conv.timestamp),
          })
          loadedMessages.push({
            id: `${conv.id}-assistant`,
            role: 'assistant',
            content: conv.assistant_message,
            timestamp: new Date(conv.timestamp),
          })
        })
        
        setMessages(loadedMessages)
        onDebugLog?.('info', `✅ Historique chargé: ${conversations.length} conversations`)
      } catch (error) {
        console.error('Erreur lors du chargement de l\'historique:', error)
        onDebugLog?.('error', `❌ Erreur chargement historique: ${error.message}`)
      } finally {
        setIsLoadingHistory(false)
      }
    }
    
    loadHistory()
  }, [])

  const handleSend = async () => {
    if (!input.trim() || isLoading) return

    const userMessage = input.trim()
    setInput('')

    // Ajouter le message utilisateur
    const newUserMsg = {
      id: Date.now(),
      role: 'user',
      content: userMessage,
      timestamp: new Date(),
    }
    setMessages((prev) => [...prev, newUserMsg])

    setIsLoading(true)

    // Log de debug
    onDebugLog?.('info', `Envoi du message: "${userMessage}"`)

    try {
      const startTime = Date.now()
      
      // Appeler l'API avec les références contextuelles
      const response = await axios.post('/api/chat', {
        message: userMessage,
        context: localStorage.getItem('userInstructions') || '',
        references: contextReferences || []
      })

      const duration = Date.now() - startTime
      onDebugLog?.('info', `Réponse reçue en ${duration}ms`)

      // Ajouter la réponse de l'assistant
      const assistantMsg = {
        id: Date.now() + 1,
        role: 'assistant',
        content: response.data.response,
        timestamp: new Date(),
        tools: response.data.tools_used || [],
        saved: response.data.saved || false,
      }
      setMessages((prev) => [...prev, assistantMsg])

      // Mettre à jour la zone 3 avec les tâches et événements
      if (onUpdate) {
        onUpdate(response.data)
      }
    } catch (error) {
      console.error('Erreur:', error)
      onDebugLog?.('error', 'Erreur lors de l\'appel API', {
        message: error.message,
        response: error.response?.data
      })
      
      const errorMsg = {
        id: Date.now() + 1,
        role: 'assistant',
        content: '❌ Désolé, une erreur s\'est produite.',
        timestamp: new Date(),
        error: true,
      }
      setMessages((prev) => [...prev, errorMsg])
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="h-full bg-white rounded-lg shadow-sm flex flex-col overflow-hidden">
      {/* Header */}
      <div className="p-4 border-b border-gray-200">
        <h2 className="font-semibold text-gray-900">💬 Conversation</h2>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {isLoadingHistory ? (
          <div className="text-center text-gray-500 mt-8">
            <Loader2 className="w-6 h-6 animate-spin mx-auto mb-2" />
            <p className="text-sm">Chargement de l'historique...</p>
          </div>
        ) : messages.length === 0 ? (
          <div className="text-center text-gray-500 mt-8">
            <p className="text-sm">Posez une question ou créez une tâche</p>
          </div>
        ) : (
          messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[80%] rounded-lg px-4 py-2 ${
                  msg.role === 'user'
                    ? 'bg-primary text-white'
                    : msg.error
                    ? 'bg-red-50 text-red-900'
                    : 'bg-gray-100 text-gray-900'
                }`}
              >
                {msg.role === 'user' ? (
                  <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                ) : (
                  <div className="text-sm prose prose-sm max-w-none prose-p:my-1 prose-ul:my-1 prose-li:my-0">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>
                      {msg.content}
                    </ReactMarkdown>
                  </div>
                )}
                
                {/* Tools utilisés */}
                {msg.tools && msg.tools.length > 0 && (
                  <div className="mt-2 pt-2 border-t border-gray-200">
                    <p className="text-xs text-gray-600">
                      🔧 Tools: {msg.tools.join(', ')}
                    </p>
                  </div>
                )}

                {/* Badge mémoire */}
                {msg.saved && (
                  <div className="mt-2 pt-2 border-t border-gray-200">
                    <span className="text-xs text-gray-600">💾 Enregistré</span>
                  </div>
                )}

                <p className="text-xs mt-1 opacity-70">
                  {msg.timestamp.toLocaleTimeString('fr-FR', {
                    hour: '2-digit',
                    minute: '2-digit',
                  })}
                </p>
              </div>
            </div>
          ))
        )}

        {/* Loading indicator */}
        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 rounded-lg px-4 py-2 flex items-center gap-2">
              <Loader2 className="w-4 h-4 animate-spin" />
              <span className="text-sm text-gray-600">L'assistant réfléchit...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="p-4 border-t border-gray-200">
        {/* Références contextuelles */}
        <ContextReferences 
          references={contextReferences}
          onRemove={onRemoveReference}
        />
        
        <div className="flex gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Posez une question, créez une tâche..."
            className="flex-1 px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent resize-none"
            rows="2"
            disabled={isLoading}
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || isLoading}
            className="px-4 bg-primary text-white rounded-lg hover:bg-blue-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Send className="w-5 h-5" />
          </button>
        </div>
        <p className="text-xs text-gray-500 mt-2">
          ℹ️ Cet échange sera mémorisé
        </p>
      </div>
    </div>
  )
}

