import { useState, useEffect } from 'react'
import { Settings, ChevronRight, ChevronLeft, Save, Bot } from 'lucide-react'

export default function SettingsPanel() {
  const [isOpen, setIsOpen] = useState(false) // Masqué par défaut
  const [activeTab, setActiveTab] = useState('llm') // Onglet actif
  const [instructions, setInstructions] = useState('')

  useEffect(() => {
    // Charger les instructions depuis localStorage
    const savedInstructions = localStorage.getItem('userInstructions')
    if (savedInstructions) {
      setInstructions(savedInstructions)
    }
  }, [])

  const handleSaveInstructions = () => {
    localStorage.setItem('userInstructions', instructions)
    alert('✅ Instructions sauvegardées !')
  }

  // Définition des onglets (préparé pour en ajouter d'autres)
  const tabs = [
    {
      id: 'llm',
      label: 'LLM',
      icon: Bot,
      title: 'Configuration LLM',
      description: 'Instructions système pour Claude'
    },
    // Prêt pour d'autres onglets :
    // { id: 'account', label: 'Compte', icon: User, title: 'Mon compte', ... },
    // { id: 'data', label: 'Données', icon: Database, title: 'Gestion des données', ... },
  ]

  const activeTabData = tabs.find(t => t.id === activeTab) || tabs[0]

  return (
    <>
      {/* Toggle button fixe à gauche - toujours visible */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="fixed left-0 top-1/2 -translate-y-1/2 z-30 w-8 h-16 bg-gray-700 hover:bg-gray-800 text-white rounded-r-lg shadow-lg flex items-center justify-center transition-all"
        title={isOpen ? 'Fermer les réglages' : 'Ouvrir les réglages'}
      >
        {isOpen ? (
          <ChevronLeft className="w-5 h-5" />
        ) : (
          <ChevronRight className="w-5 h-5" />
        )}
      </button>

      {/* Panneau de réglages - slide depuis la gauche */}
      <div
        className={`fixed left-0 top-0 bottom-0 z-20 bg-white shadow-2xl transition-transform duration-300 ease-in-out ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
        style={{ width: '320px' }}
      >
        <div className="h-full flex">
          {/* Onglets verticaux */}
          <div className="w-16 bg-gray-800 flex flex-col items-center py-4 gap-2">
            {tabs.map((tab) => {
              const Icon = tab.icon
              const isActive = activeTab === tab.id
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`w-12 h-12 rounded-lg flex items-center justify-center transition-all ${
                    isActive
                      ? 'bg-primary text-white shadow-lg'
                      : 'text-gray-400 hover:bg-gray-700 hover:text-white'
                  }`}
                  title={tab.label}
                >
                  <Icon className="w-5 h-5" />
                </button>
              )
            })}
          </div>

          {/* Contenu de l'onglet actif */}
          <div className="flex-1 flex flex-col overflow-hidden">
            {/* Header */}
            <div className="p-4 border-b border-gray-200 bg-gray-50">
              <div className="flex items-center gap-2 mb-1">
                <Settings className="w-5 h-5 text-gray-600" />
                <h2 className="font-semibold text-gray-900">{activeTabData.title}</h2>
              </div>
              {activeTabData.description && (
                <p className="text-xs text-gray-500">{activeTabData.description}</p>
              )}
            </div>

            {/* Content scrollable */}
            <div className="flex-1 overflow-y-auto p-4">
              {activeTab === 'llm' && (
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      📝 Instructions système
                    </label>
                    <p className="text-xs text-gray-500 mb-2">
                      Ces instructions sont automatiquement ajoutées au contexte de chaque conversation avec Claude.
                    </p>
                    <textarea
                      value={instructions}
                      onChange={(e) => setInstructions(e.target.value)}
                      placeholder="Exemples:&#10;&#10;• Mon bureau est à Paris 15ème&#10;• Je travaille pour Acme Corp&#10;• Ma semaine: Lun-Ven 9h-18h&#10;• Mes priorités: famille > travail&#10;• Mes contraintes: pas de réunions avant 10h"
                      className="w-full h-64 px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent resize-none font-mono"
                    />
                  </div>

                  <button
                    onClick={handleSaveInstructions}
                    className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-primary text-white rounded-lg hover:bg-blue-700 transition"
                  >
                    <Save className="w-4 h-4" />
                    Sauvegarder
                  </button>

                  <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
                    <p className="text-xs text-blue-800">
                      💡 <strong>Astuce :</strong> Soyez précis ! Plus vos instructions sont détaillées, 
                      meilleur sera l'assistant dans la gestion de vos tâches et événements.
                    </p>
                  </div>
                </div>
              )}

              {/* Placeholder pour les futurs onglets */}
              {activeTab !== 'llm' && (
                <div className="text-center py-12">
                  <p className="text-gray-500">Contenu à venir...</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Backdrop semi-transparent quand ouvert */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black bg-opacity-20 z-10 transition-opacity"
          onClick={() => setIsOpen(false)}
        />
      )}
    </>
  )
}
