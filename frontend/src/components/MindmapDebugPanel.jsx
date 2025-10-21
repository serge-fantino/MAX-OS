import React, { useState, useEffect } from 'react';
import { Bug, Database, Network, AlertTriangle, CheckCircle } from 'lucide-react';
import VisTest from './VisTest';

const MindmapDebugPanel = ({ mindmapData, nodes, edges, networkRef }) => {
  const [debugInfo, setDebugInfo] = useState({});
  const [apiTest, setApiTest] = useState(null);
  const [showVisTest, setShowVisTest] = useState(false);

  // Collecter les infos de debug
  useEffect(() => {
    const debug = {
      // Données de base
      hasData: !!mindmapData,
      hasNodes: !!(mindmapData && mindmapData.nodes),
      hasLinks: !!(mindmapData && mindmapData.links),
      nodesCount: mindmapData?.nodes?.length || 0,
      linksCount: mindmapData?.links?.length || 0,
      
      // Types de données
      dataType: typeof mindmapData,
      nodesType: typeof mindmapData?.nodes,
      linksType: typeof mindmapData?.links,
      
      // vis.js
      networkExists: !!networkRef?.current,
      visNodesCount: nodes?.length || 0,
      visEdgesCount: edges?.length || 0,
      
      // Timestamp
      timestamp: new Date().toISOString()
    };
    
    setDebugInfo(debug);
  }, [mindmapData, nodes, edges, networkRef]);

  // Tester l'API
  const testAPI = async () => {
    try {
      console.log('🔍 Test API: Début...');
      const response = await fetch('/api/mindmaps');
      const data = await response.json();
      console.log('🔍 Test API: Réponse:', data);
      
      setApiTest({
        status: 'success',
        count: data.mindmaps?.length || 0,
        data: data
      });
    } catch (error) {
      console.error('❌ Test API: Erreur:', error);
      setApiTest({
        status: 'error',
        error: error.message
      });
    }
  };

  return (
    <div className="h-full overflow-auto p-4 bg-gray-50">
      <div className="space-y-4">
        {/* Header */}
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-800 flex items-center">
            <Bug className="w-5 h-5 mr-2" />
            Debug Mindmap
          </h3>
          <div className="flex space-x-2">
            <button
              onClick={() => setShowVisTest(!showVisTest)}
              className="px-3 py-1 bg-purple-500 text-white rounded text-sm hover:bg-purple-600"
            >
              {showVisTest ? 'Masquer' : 'Tester'} vis.js
            </button>
            <button
              onClick={testAPI}
              className="px-3 py-1 bg-blue-500 text-white rounded text-sm hover:bg-blue-600"
            >
              Tester API
            </button>
          </div>
        </div>

        {/* Status général */}
        <div className="bg-white border rounded-lg p-4">
          <h4 className="font-medium text-gray-800 mb-3 flex items-center">
            <CheckCircle className="w-4 h-4 mr-2" />
            Status Général
          </h4>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div className="space-y-2">
              <div className="flex items-center">
                <span className="w-2 h-2 rounded-full bg-green-400 mr-2"></span>
                Données: {debugInfo.hasData ? '✅' : '❌'}
              </div>
              <div className="flex items-center">
                <span className="w-2 h-2 rounded-full bg-blue-400 mr-2"></span>
                Nœuds: {debugInfo.hasNodes ? '✅' : '❌'} ({debugInfo.nodesCount})
              </div>
              <div className="flex items-center">
                <span className="w-2 h-2 rounded-full bg-purple-400 mr-2"></span>
                Liens: {debugInfo.hasLinks ? '✅' : '❌'} ({debugInfo.linksCount})
              </div>
            </div>
            <div className="space-y-2">
              <div className="flex items-center">
                <span className="w-2 h-2 rounded-full bg-orange-400 mr-2"></span>
                Réseau vis.js: {debugInfo.networkExists ? '✅' : '❌'}
              </div>
              <div className="flex items-center">
                <span className="w-2 h-2 rounded-full bg-red-400 mr-2"></span>
                vis.js Nœuds: {debugInfo.visNodesCount}
              </div>
              <div className="flex items-center">
                <span className="w-2 h-2 rounded-full bg-yellow-400 mr-2"></span>
                vis.js Liens: {debugInfo.visEdgesCount}
              </div>
            </div>
          </div>
        </div>

        {/* Test API */}
        {apiTest && (
          <div className={`border rounded-lg p-4 ${
            apiTest.status === 'success' ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'
          }`}>
            <h4 className="font-medium mb-2 flex items-center">
              <Database className="w-4 h-4 mr-2" />
              Test API
            </h4>
            {apiTest.status === 'success' ? (
              <div className="text-sm text-green-700">
                ✅ API fonctionne - {apiTest.count} mindmaps trouvées
              </div>
            ) : (
              <div className="text-sm text-red-700">
                ❌ Erreur API: {apiTest.error}
              </div>
            )}
          </div>
        )}

        {/* Types de données */}
        <div className="bg-white border rounded-lg p-4">
          <h4 className="font-medium text-gray-800 mb-3">Types de Données</h4>
          <div className="text-sm space-y-1">
            <div>mindmapData: <code className="bg-gray-100 px-1 rounded">{debugInfo.dataType}</code></div>
            <div>nodes: <code className="bg-gray-100 px-1 rounded">{debugInfo.nodesType}</code></div>
            <div>links: <code className="bg-gray-100 px-1 rounded">{debugInfo.linksType}</code></div>
          </div>
        </div>

        {/* Données brutes */}
        <div className="bg-white border rounded-lg p-4">
          <h4 className="font-medium text-gray-800 mb-3">Données Brutes</h4>
          <pre className="text-xs bg-gray-100 p-3 rounded border overflow-auto max-h-64">
            {JSON.stringify(mindmapData, null, 2)}
          </pre>
        </div>

        {/* Nœuds vis.js */}
        <div className="bg-white border rounded-lg p-4">
          <h4 className="font-medium text-gray-800 mb-3">Nœuds vis.js</h4>
          <pre className="text-xs bg-gray-100 p-3 rounded border overflow-auto max-h-64">
            {JSON.stringify(nodes, null, 2)}
          </pre>
        </div>

        {/* Liens vis.js */}
        <div className="bg-white border rounded-lg p-4">
          <h4 className="font-medium text-gray-800 mb-3">Liens vis.js</h4>
          <pre className="text-xs bg-gray-100 p-3 rounded border overflow-auto max-h-64">
            {JSON.stringify(edges, null, 2)}
          </pre>
        </div>

        {/* Test vis.js */}
        {showVisTest && (
          <div className="bg-white border rounded-lg p-4">
            <h4 className="font-medium text-gray-800 mb-3">Test vis.js</h4>
            <VisTest />
          </div>
        )}

        {/* Actions de debug */}
        <div className="bg-white border rounded-lg p-4">
          <h4 className="font-medium text-gray-800 mb-3">Actions de Debug</h4>
          <div className="space-y-2">
            <button
              onClick={() => {
                console.log('🔍 DEBUG COMPLET:', {
                  mindmapData,
                  debugInfo,
                  nodes,
                  edges,
                  networkExists: !!networkRef?.current
                });
                alert('Debug info logged to console!');
              }}
              className="w-full px-3 py-2 bg-yellow-500 text-white rounded text-sm hover:bg-yellow-600"
            >
              Log Debug Info
            </button>
            
            <button
              onClick={() => {
                if (networkRef?.current) {
                  console.log('🔍 Network Info:', networkRef.current);
                  alert('Network info logged to console!');
                } else {
                  alert('Network not initialized!');
                }
              }}
              className="w-full px-3 py-2 bg-blue-500 text-white rounded text-sm hover:bg-blue-600"
            >
              Log Network Info
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MindmapDebugPanel;
