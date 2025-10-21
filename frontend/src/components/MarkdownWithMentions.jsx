import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import rehypeRaw from 'rehype-raw'
import { CheckSquare, Calendar, Folder, User, MapPin } from 'lucide-react'
import { visit } from 'unist-util-visit'

// Composant pour un bouton de mention
const MentionButton = ({ type, id, label, onOpenDetail }) => {
  const getIcon = (type) => {
    switch (type) {
      case 'task': return CheckSquare
      case 'event': return Calendar
      case 'project': return Folder
      case 'person': return User
      case 'location': return MapPin
      default: return Folder
    }
  }

  const getColor = (type) => {
    switch (type) {
      case 'task': return 'text-blue-600 hover:text-blue-800'
      case 'event': return 'text-purple-600 hover:text-purple-800'
      case 'project': return 'text-green-600 hover:text-green-800'
      case 'person': return 'text-orange-600 hover:text-orange-800'
      case 'location': return 'text-blue-600 hover:text-blue-800'
      default: return 'text-gray-600 hover:text-gray-800'
    }
  }

  const Icon = getIcon(type)
  const colorClass = getColor(type)

  return (
    <button
      onClick={(e) => {
        e.preventDefault()
        e.stopPropagation()
        // console.log('🎯 Mention cliquée:', { type, id, label })
        onOpenDetail?.(type, id)
      }}
      className={`inline-flex items-center gap-1 px-2 py-1 rounded-md bg-gray-100 hover:bg-gray-200 transition-colors ${colorClass} text-sm font-medium cursor-pointer`}
      title={`Ouvrir ${type}: ${label}`}
    >
      <Icon className="w-3 h-3" />
      {label}
    </button>
  )
}

// Composant pour traiter le texte avec mentions
const TextWithMentions = ({ children, onOpenDetail }) => {
  if (typeof children !== 'string') return children
  
  // console.log('🔍 Traitement du texte:', children)
  
  const mentionRegex = /@\[([^:]+):([^:]+):([^\]]+)\]/g
  const parts = []
  let lastIndex = 0
  let match

  while ((match = mentionRegex.exec(children)) !== null) {
    const [fullMatch, type, id, label] = match
    const startIndex = match.index
    
    // console.log('🎯 Mention trouvée:', { type, id, label, fullMatch })

    // Ajouter le texte avant la mention
    if (startIndex > lastIndex) {
      parts.push(children.slice(lastIndex, startIndex))
    }

    // Ajouter la mention comme composant
    parts.push(
      <MentionButton
        key={`${type}-${id}-${startIndex}`}
        type={type}
        id={id}
        label={label}
        onOpenDetail={onOpenDetail}
      />
    )

    lastIndex = startIndex + fullMatch.length
  }

  // Ajouter le texte restant
  if (lastIndex < children.length) {
    parts.push(children.slice(lastIndex))
  }

  return parts.length > 0 ? parts : children
}

// Plugin remark pour transformer les mentions
function remarkMentions() {
  return (tree) => {
    visit(tree, 'text', (node) => {
      if (node.value && node.value.includes('@[')) {
        // console.log('🔍 Nœud texte avec mentions:', node.value)
        
        const mentionRegex = /@\[([^:]+):([^:]+):([^\]]+)\]/g
        const parts = []
        let lastIndex = 0
        let match
        
        while ((match = mentionRegex.exec(node.value)) !== null) {
          const [fullMatch, type, id, label] = match
          const startIndex = match.index
          
          // console.log('🎯 Mention trouvée dans AST:', { type, id, label, fullMatch })
          
          // Ajouter le texte avant la mention
          if (startIndex > lastIndex) {
            parts.push({
              type: 'text',
              value: node.value.slice(lastIndex, startIndex)
            })
          }
          
          // Ajouter la mention comme élément HTML personnalisé
          parts.push({
            type: 'html',
            value: `<span class="mention-button" data-mention-type="${type}" data-mention-id="${id}" data-mention-label="${label}">${label}</span>`
          })
          
          lastIndex = startIndex + fullMatch.length
        }
        
        // Ajouter le texte restant
        if (lastIndex < node.value.length) {
          parts.push({
            type: 'text',
            value: node.value.slice(lastIndex)
          })
        }
        
        // Remplacer le nœud texte par les parties
        if (parts.length > 0 && node.parent && node.parent.children) {
          const parent = node.parent
          const index = parent.children.indexOf(node)
          if (index !== -1) {
            // Remplacer le nœud par les parties
            parent.children.splice(index, 1, ...parts)
            // Marquer comme modifié pour éviter de retraiter
            node._processed = true
          }
        }
      }
    })
  }
}

export default function MarkdownWithMentions({ content, onOpenDetail }) {
  // console.log('🔍 Contenu reçu:', content)

  // Fonction pour transformer les mentions en HTML
  const transformMentionsToHTML = (text) => {
    if (!text || typeof text !== 'string') return text
    
    // console.log('🔍 Traitement du texte:', text)
    
    const mentionRegex = /@\[([^:]+):([^:]+):([^\]]+)\]/g
    
    return text.replace(mentionRegex, (match, type, id, label) => {
      // console.log('🎯 Mention trouvée:', { type, id, label, match })
      
      const getIcon = (type) => {
        switch (type) {
          case 'task': return '📋'
          case 'event': return '📅'
          case 'project': return '📁'
          case 'person': return '👤'
          case 'location': return '📍'
          default: return '📁'
        }
      }

      const getColor = (type) => {
        switch (type) {
          case 'task': return '#2563eb'
          case 'event': return '#7c3aed'
          case 'project': return '#16a34a'
          case 'person': return '#ea580c'
          case 'location': return '#2563eb'
          default: return '#6b7280'
        }
      }

      const icon = getIcon(type)
      const color = getColor(type)
      
      // Échapper les guillemets dans les attributs HTML
      const escapedLabel = label.replace(/"/g, '&quot;')
      const escapedTitle = `Ouvrir ${type}: ${label}`.replace(/"/g, '&quot;')
      
      // Créer un bouton HTML directement
      return `<button class="mention-button inline-flex items-center gap-1 px-2 py-1 rounded-md bg-gray-100 hover:bg-gray-200 transition-colors text-sm font-medium cursor-pointer" style="color: ${color}" title="${escapedTitle}" data-mention-type="${type}" data-mention-id="${id}" data-mention-label="${escapedLabel}"><span>${icon}</span> ${label}</button>`
    })
  }

  // Gérer les clics sur les mentions
  const handleClick = (e) => {
    if (e.target.classList.contains('mention-button')) {
      e.preventDefault()
      e.stopPropagation()
      
      const type = e.target.dataset.mentionType
      const id = e.target.dataset.mentionId
      const label = e.target.dataset.mentionLabel
      
      // console.log('🎯 Mention cliquée:', { type, id, label })
      onOpenDetail?.(type, id)
    }
  }

  // Traiter le contenu pour remplacer les mentions par du HTML
  const processedContent = transformMentionsToHTML(content)
  // console.log('🔍 Contenu traité:', processedContent)

  return (
    <div 
      className="text-sm prose prose-sm max-w-none prose-p:my-1 prose-ul:my-1 prose-li:my-0"
      onClick={handleClick}
    >
      <ReactMarkdown 
        remarkPlugins={[remarkGfm]}
        rehypePlugins={[rehypeRaw]}
        components={{
          // Override pour les boutons avec mentions
          button: ({ children, className, ...props }) => {
            if (className && className.includes('mention-button')) {
              const type = props['data-mention-type']
              const id = props['data-mention-id']
              const label = props['data-mention-label']
              
              return (
                <MentionButton
                  type={type}
                  id={id}
                  label={label}
                  onOpenDetail={onOpenDetail}
                />
              )
            }
            return <button className={className} {...props}>{children}</button>
          }
        }}
      >
        {processedContent}
      </ReactMarkdown>
    </div>
  )
}
