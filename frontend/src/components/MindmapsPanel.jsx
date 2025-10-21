import React, { useState, useEffect } from 'react';
import { 
  Plus, 
  Search, 
  Trash2, 
  Edit3, 
  Eye,
  Calendar,
  FileText,
  Link2,
  Bug
} from 'lucide-react';
import MindmapViewer from './MindmapViewer';
import MindmapDebugPanel from './MindmapDebugPanel';

const MindmapsPanel = ({ onAddReference, onOpenDetail }) => {
  const [mindmaps, setMindmaps] = useState([]);
  const [selectedMindmap, setSelectedMindmap] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [viewMode, setViewMode] = useState('list'); // 'list', 'viewer', 'create', 'debug'
  const [isCreating, setIsCreating] = useState(false);
  const [newMindmap, setNewMindmap] = useState({
    title: '',
    description: '',
    mindmap_data: { nodes: [], links: [] }
  });

  // Charger les mindmaps
  const loadMindmaps = async () => {
    setIsLoading(true);
    try {
      console.log('🔍 MindmapsPanel: Chargement des mindmaps...');
      const response = await fetch(`/api/mindmaps?query=${encodeURIComponent(searchQuery)}`);
      const data = await response.json();
      console.log('🔍 MindmapsPanel: Données reçues:', data);
      console.log('🔍 MindmapsPanel: Nombre de mindmaps:', data.mindmaps?.length || 0);
      setMindmaps(data.mindmaps || []);
    } catch (error) {
      console.error('❌ Erreur lors du chargement des mindmaps:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // Charger au montage et lors du changement de recherche
  useEffect(() => {
    loadMindmaps();
  }, [searchQuery]);

  // Créer une nouvelle mindmap
  const handleCreateMindmap = async () => {
    if (!newMindmap.title.trim()) return;

    try {
      const response = await fetch('/api/mindmaps', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(newMindmap),
      });

      if (response.ok) {
        const createdMindmap = await response.json();
        setMindmaps([createdMindmap, ...mindmaps]);
        setSelectedMindmap(createdMindmap);
        setViewMode('viewer');
        setIsCreating(false);
        setNewMindmap({ title: '', description: '', mindmap_data: { nodes: [], links: [] } });
      }
    } catch (error) {
      console.error('Erreur lors de la création:', error);
    }
  };

  // Supprimer une mindmap
  const handleDeleteMindmap = async (mindmapId) => {
    if (!confirm('Êtes-vous sûr de vouloir supprimer cette mindmap ?')) return;

    try {
      const response = await fetch(`/api/mindmaps/${mindmapId}`, {
        method: 'DELETE',
      });

      if (response.ok) {
        setMindmaps(mindmaps.filter(m => m.id !== mindmapId));
        if (selectedMindmap?.id === mindmapId) {
          setSelectedMindmap(null);
          setViewMode('list');
        }
      }
    } catch (error) {
      console.error('Erreur lors de la suppression:', error);
    }
  };

  // Mettre à jour une mindmap
  const handleUpdateMindmap = async (updatedData) => {
    if (!selectedMindmap) return;

    try {
      const response = await fetch(`/api/mindmaps/${selectedMindmap.id}`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(updatedData),
      });

      if (response.ok) {
        const updatedMindmap = await response.json();
        setSelectedMindmap(updatedMindmap);
        setMindmaps(mindmaps.map(m => m.id === updatedMindmap.id ? updatedMindmap : m));
      }
    } catch (error) {
      console.error('Erreur lors de la mise à jour:', error);
    }
  };

  // Formater la date
  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('fr-FR', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  // Compter les nœuds et liens
  const getMindmapStats = (mindmap) => {
    const nodes = mindmap.mindmap_data?.nodes || [];
    const links = mindmap.mindmap_data?.links || [];
    return { nodes: nodes.length, links: links.length };
  };

  if (viewMode === 'viewer' && selectedMindmap) {
    return (
      <div className="flex flex-col h-full">
        {/* Barre de navigation */}
        <div className="flex items-center justify-between p-3 bg-gray-50 border-b">
          <div className="flex items-center space-x-3">
            <button
              onClick={() => setViewMode('list')}
              className="text-gray-600 hover:text-gray-800"
            >
              ← Retour à la liste
            </button>
            <div>
              <h3 className="font-semibold text-gray-800">{selectedMindmap.title}</h3>
              {selectedMindmap.description && (
                <p className="text-sm text-gray-600">{selectedMindmap.description}</p>
              )}
            </div>
          </div>
          
          <div className="flex items-center space-x-2">
            <button
              onClick={() => handleDeleteMindmap(selectedMindmap.id)}
              className="flex items-center space-x-1 px-2 py-1 text-xs bg-red-100 text-red-700 rounded hover:bg-red-200"
            >
              <Trash2 className="w-3 h-3" />
              <span>Supprimer</span>
            </button>
          </div>
        </div>

        {/* Visualiseur */}
        <div className="flex-1">
          <MindmapViewer
            key={selectedMindmap.id} // Clé stable pour éviter le remontage
            mindmapData={selectedMindmap.mindmap_data}
            onUpdate={handleUpdateMindmap}
            onAddReference={onAddReference}
            onOpenDetail={onOpenDetail}
            isEditable={true}
          />
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      {/* En-tête */}
      <div className="p-4 border-b bg-gray-50">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-800">Mindmaps</h2>
          <button
            onClick={() => setIsCreating(true)}
            className="flex items-center space-x-2 px-3 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            <Plus className="w-4 h-4" />
            <span>Nouvelle mindmap</span>
          </button>
          
          <button
            onClick={() => setViewMode('debug')}
            className="flex items-center space-x-2 px-3 py-2 bg-yellow-600 text-white rounded-lg hover:bg-yellow-700"
            title="Panneau de debug"
          >
            <Bug className="w-4 h-4" />
            <span>Debug</span>
          </button>
        </div>

        {/* Barre de recherche */}
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
          <input
            type="text"
            placeholder="Rechercher des mindmaps..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>
      </div>

      {/* Formulaire de création */}
      {isCreating && (
        <div className="p-4 border-b bg-blue-50">
          <div className="space-y-3">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Titre *
              </label>
              <input
                type="text"
                value={newMindmap.title}
                onChange={(e) => setNewMindmap({ ...newMindmap, title: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                placeholder="Titre de la mindmap..."
                autoFocus
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Description
              </label>
              <textarea
                value={newMindmap.description}
                onChange={(e) => setNewMindmap({ ...newMindmap, description: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                placeholder="Description de la mindmap..."
                rows={2}
              />
            </div>
            <div className="flex items-center space-x-2">
              <button
                onClick={handleCreateMindmap}
                disabled={!newMindmap.title.trim()}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Créer
              </button>
              <button
                onClick={() => {
                  setIsCreating(false);
                  setNewMindmap({ title: '', description: '', mindmap_data: { nodes: [], links: [] } });
                }}
                className="px-4 py-2 bg-gray-300 text-gray-700 rounded-lg hover:bg-gray-400"
              >
                Annuler
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Liste des mindmaps */}
      <div className="flex-1 overflow-y-auto">
        {isLoading ? (
          <div className="flex items-center justify-center h-32">
            <div className="text-gray-500">Chargement...</div>
          </div>
        ) : mindmaps.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-32 text-gray-500">
            <FileText className="w-8 h-8 mb-2" />
            <div>Aucune mindmap trouvée</div>
            {searchQuery && (
              <div className="text-sm mt-1">
                Essayez de modifier votre recherche
              </div>
            )}
          </div>
        ) : (
          <div className="p-4 space-y-3">
            {mindmaps.map((mindmap) => {
              const stats = getMindmapStats(mindmap);
              return (
                <div
                  key={mindmap.id}
                  className="p-4 border border-gray-200 rounded-lg hover:border-gray-300 hover:shadow-sm transition-all"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h3 className="font-medium text-gray-900 mb-1">
                        {mindmap.title}
                      </h3>
                      {mindmap.description && (
                        <p className="text-sm text-gray-600 mb-2">
                          {mindmap.description}
                        </p>
                      )}
                      
                      <div className="flex items-center space-x-4 text-xs text-gray-500">
                        <div className="flex items-center space-x-1">
                          <Calendar className="w-3 h-3" />
                          <span>{formatDate(mindmap.created_at)}</span>
                        </div>
                        <div className="flex items-center space-x-1">
                          <FileText className="w-3 h-3" />
                          <span>{stats.nodes} nœuds, {stats.links} liens</span>
                        </div>
                      </div>
                    </div>
                    
                    <div className="flex items-center space-x-2 ml-4">
                      <button
                        onClick={() => {
                          console.log('🔍 MindmapsPanel: Mindmap sélectionnée:', mindmap);
                          console.log('🔍 MindmapsPanel: mindmap_data:', mindmap.mindmap_data);
                          console.log('🔍 MindmapsPanel: Type de mindmap_data:', typeof mindmap.mindmap_data);
                          setSelectedMindmap(mindmap);
                          setViewMode('viewer');
                        }}
                        className="flex items-center space-x-1 px-2 py-1 text-xs bg-blue-100 text-blue-700 rounded hover:bg-blue-200"
                        title="Ouvrir la mindmap"
                      >
                        <Eye className="w-3 h-3" />
                        <span>Ouvrir</span>
                      </button>
                      
                      <button
                        onClick={() => handleDeleteMindmap(mindmap.id)}
                        className="flex items-center space-x-1 px-2 py-1 text-xs bg-red-100 text-red-700 rounded hover:bg-red-200"
                        title="Supprimer la mindmap"
                      >
                        <Trash2 className="w-3 h-3" />
                        <span>Supprimer</span>
                      </button>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Instructions */}
      <div className="p-3 bg-gray-50 border-t text-center">
        <div className="text-sm text-gray-600">
          Créez des mindmaps pour visualiser les relations entre vos projets, tâches et événements
        </div>
      </div>
    </div>
  );

  // Mode debug
  if (viewMode === 'debug') {
    return (
      <div className="flex flex-col h-full">
        <div className="p-4 border-b bg-gray-50">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-gray-800">Debug Mindmap</h2>
            <button
              onClick={() => setViewMode('list')}
              className="px-3 py-1 bg-gray-500 text-white rounded text-sm hover:bg-gray-600"
            >
              Retour
            </button>
          </div>
        </div>
        <MindmapDebugPanel 
          mindmapData={selectedMindmap?.mindmap_data}
          nodes={selectedMindmap?.mindmap_data?.nodes || []}
          edges={selectedMindmap?.mindmap_data?.links || []}
          networkRef={null}
        />
      </div>
    );
  }
};

export default MindmapsPanel;
