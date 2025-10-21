import React, { useEffect, useRef, useState } from 'react';
import { Network } from 'vis-network';
import { DataSet } from 'vis-data';
import { 
  Plus, 
  Trash2, 
  Edit3, 
  Link, 
  Save, 
  X,
  Eye,
  EyeOff,
  Code,
  Bug,
  ZoomIn,
  ZoomOut,
  Maximize,
  RotateCcw,
  RefreshCw,
  Activity
} from 'lucide-react';

const MindmapViewer = ({ 
  mindmapData, 
  onUpdate, 
  onAddReference,
  onOpenDetail,
  isEditable = true 
}) => {
  const networkRef = useRef(null);
  const containerRef = useRef(null);
  const [nodes, setNodes] = useState(new DataSet([]));
  const [edges, setEdges] = useState(new DataSet([]));
  const nodesRef = useRef(nodes);
  const edgesRef = useRef(edges);
  const isInitializedRef = useRef(false);
  const isDestroyingRef = useRef(false);
  const lastDataRef = useRef(null);
  const initializationAttemptedRef = useRef(false);
  const [selectedNode, setSelectedNode] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const [editValue, setEditValue] = useState('');
  const [showReferences, setShowReferences] = useState(true);
  const [viewMode, setViewMode] = useState('visual'); // 'visual' ou 'json'
  const [debugInfo, setDebugInfo] = useState({});
  const [zoomLevel, setZoomLevel] = useState(1);

  // Fonction pour configurer les événements du réseau
  const setupNetworkEvents = () => {
    if (networkRef.current && !networkRef.current._eventsConfigured) {
      console.log('🔍 MindmapViewer: Configuration des événements du réseau');
      
      networkRef.current.on('selectNode', (params) => {
        console.log('🔍 MindmapViewer: Nœud sélectionné:', params.nodes);
        if (params.nodes.length > 0) {
          const nodeId = params.nodes[0];
          const node = nodesRef.current.get(nodeId);
          console.log('🔍 MindmapViewer: Nœud trouvé:', node);
          setSelectedNode(node);
        }
      });

      networkRef.current.on('deselectNode', () => {
        console.log('🔍 MindmapViewer: Nœud désélectionné');
        setSelectedNode(null);
        setIsEditing(false);
      });

      // Événements de debug pour détecter les problèmes
      let hoverStartTime = null;
      
      networkRef.current.on('hoverNode', (params) => {
        hoverStartTime = Date.now();
        console.log('🔍 MindmapViewer: Hover START sur nœud:', params.node, new Date().toISOString());
        
        // Timer pour détecter si quelque chose se déclenche après un délai
        setTimeout(() => {
          if (hoverStartTime && Date.now() - hoverStartTime > 2000) {
            console.log('🔍 MindmapViewer: Hover prolongé détecté (>2s)');
            if (!networkRef.current) {
              console.log('❌ MindmapViewer: Réseau détruit pendant hover prolongé !');
            }
          }
        }, 2000);
        
        // Ne pas déclencher de setState ici pour éviter les re-renders
      });

      networkRef.current.on('blurNode', (params) => {
        if (hoverStartTime) {
          const hoverDuration = Date.now() - hoverStartTime;
          console.log('🔍 MindmapViewer: Hover END sur nœud:', params.node, `Durée: ${hoverDuration}ms`);
          hoverStartTime = null;
        }
        // Ne pas déclencher de setState ici pour éviter les re-renders
      });

      // Détecter seulement les événements critiques
      const criticalEvents = [
        'hoverNode', 'blurNode', 'selectNode', 'deselectNode',
        'startStabilization', 'stabilizationIterationsDone', 'stabilized'
      ];

      criticalEvents.forEach(eventName => {
        networkRef.current.on(eventName, (params) => {
          console.log(`🔍 MindmapViewer: Événement ${eventName}:`, params);
        });
      });

      // Détecter si le réseau est détruit
      const originalDestroy = networkRef.current.destroy;
      networkRef.current.destroy = function() {
        if (!isDestroyingRef.current) {
          console.log('❌ MindmapViewer: RÉSEAU DÉTRUIT INATTENDUMENT !');
          console.trace('Stack trace de la destruction:');
          isDestroyingRef.current = true;
        }
        return originalDestroy.call(this);
      };

      networkRef.current.on('doubleClick', (params) => {
        console.log('🔍 MindmapViewer: Double-clic sur nœud:', params.nodes);
        if (params.nodes.length > 0 && isEditable) {
          const nodeId = params.nodes[0];
          const node = nodesRef.current.get(nodeId);
          setSelectedNode(node);
          setEditValue(node.label);
          setIsEditing(true);
        }
      });

      // Clic droit pour menu contextuel
      networkRef.current.on('oncontext', (params) => {
        if (isEditable) {
          params.event.preventDefault();
          // TODO: Implémenter menu contextuel
        }
      });

      // Marquer les événements comme configurés
      networkRef.current._eventsConfigured = true;
    }
  };

  // Fonctions de zoom et viewport
  const zoomIn = () => {
    if (networkRef.current) {
      const scale = networkRef.current.getScale();
      networkRef.current.moveTo({ scale: scale * 1.2 });
      setZoomLevel(scale * 1.2);
    }
  };

  const zoomOut = () => {
    if (networkRef.current) {
      const scale = networkRef.current.getScale();
      networkRef.current.moveTo({ scale: scale * 0.8 });
      setZoomLevel(scale * 0.8);
    }
  };

  const fitToScreen = () => {
    if (networkRef.current) {
      networkRef.current.fit({
        animation: {
          duration: 1000,
          easingFunction: 'easeInOutQuad'
        }
      });
      setTimeout(() => {
        const scale = networkRef.current.getScale();
        setZoomLevel(scale);
      }, 100);
    }
  };

  const resetView = () => {
    if (networkRef.current) {
      networkRef.current.moveTo({ scale: 1, position: { x: 0, y: 0 } });
      setZoomLevel(1);
    }
  };

  const forceRefresh = () => {
    console.log('🔍 MindmapViewer: Force refresh...');
    
    // Détruire le réseau existant
    if (networkRef.current) {
      networkRef.current.destroy();
      networkRef.current = null;
    }
    
    // Attendre un peu puis recréer
    setTimeout(() => {
      if (containerRef.current) {
        const containerRect = containerRef.current.getBoundingClientRect();
        console.log('🔍 MindmapViewer: Force refresh - Container size:', containerRect);
        
        if (containerRect.width > 0 && containerRect.height > 0) {
          try {
            networkRef.current = new Network(containerRef.current, { nodes, edges }, options);
            console.log('🔍 MindmapViewer: Réseau recréé avec succès');
            
            setTimeout(() => {
              if (networkRef.current) {
                networkRef.current.fit({
                  animation: {
                    duration: 500,
                    easingFunction: 'easeInOutQuad'
                  }
                });
                const scale = networkRef.current.getScale();
                setZoomLevel(scale);
                console.log('🔍 MindmapViewer: Vue ajustée après refresh, zoom:', scale);
              }
            }, 100);
          } catch (error) {
            console.error('❌ MindmapViewer: Erreur lors du refresh:', error);
          }
        } else {
          console.error('❌ MindmapViewer: Container trop petit pour refresh:', containerRect);
        }
      }
    }, 100);
  };

  const fullDiagnostic = () => {
    const diagnostic = {
      timestamp: new Date().toISOString(),
      container: {
        exists: !!containerRef.current,
        size: containerRef.current?.getBoundingClientRect(),
        visible: containerRef.current?.offsetParent !== null
      },
      network: {
        exists: !!networkRef.current,
        scale: networkRef.current?.getScale(),
        position: networkRef.current?.getViewPosition()
      },
      data: {
        mindmapData,
        nodesCount: nodes.length,
        edgesCount: edges.length,
        nodesData: nodes.get(),
        edgesData: edges.get()
      },
      debugInfo
    };
    
    console.log('🔍 DIAGNOSTIC COMPLET:', diagnostic);
    alert(`Diagnostic complet logged to console!\n\nContainer: ${diagnostic.container.exists ? 'OK' : 'MISSING'}\nNetwork: ${diagnostic.network.exists ? 'OK' : 'MISSING'}\nNodes: ${diagnostic.data.nodesCount}\nEdges: ${diagnostic.data.edgesCount}`);
  };

  // Configuration du réseau
  const options = {
    nodes: {
      shape: 'dot',
      size: 20,
      font: {
        size: 14,
        color: '#333'
      },
      borderWidth: 2,
      shadow: true,
      chosen: {
        node: function(values, id, selected, hovering) {
          if (selected) {
            values.borderWidth = 4;
            values.borderColor = '#3b82f6';
          }
        }
      }
    },
    edges: {
      width: 2,
      color: { color: '#666', highlight: '#3b82f6' },
      smooth: {
        type: 'continuous',
        roundness: 0.2
      },
      arrows: {
        to: { enabled: true, scaleFactor: 0.8 }
      }
    },
    physics: {
      enabled: false, // Désactiver temporairement la physique
      stabilization: { 
        iterations: 100,
        updateInterval: 50,
        onlyDynamicEdges: false,
        fit: true
      }
    },
    interaction: {
      dragNodes: isEditable,
      dragView: true,
      zoomView: true,
      selectConnectedEdges: false,
      hover: true,
      hideEdgesOnDrag: false,
      hideEdgesOnZoom: false
    }
  };

  // Initialiser le réseau (une seule fois au montage)
  useEffect(() => {
    console.log('🔍 MindmapViewer: Initialisation du réseau', { 
      container: !!containerRef.current, 
      network: !!networkRef.current,
      containerSize: containerRef.current?.getBoundingClientRect(),
      timestamp: new Date().toISOString(),
      isInitialized: isInitializedRef.current,
      attempted: initializationAttemptedRef.current
    });
    
    // Protection contre les initialisations multiples
    if (isInitializedRef.current || initializationAttemptedRef.current) {
      console.log('⚠️ MindmapViewer: Déjà initialisé ou tentative en cours, ignorer');
      return;
    }
    
    initializationAttemptedRef.current = true;
    
    const initializeNetwork = () => {
      if (containerRef.current && !networkRef.current && !isInitializedRef.current) {
        const containerRect = containerRef.current.getBoundingClientRect();
        console.log('🔍 MindmapViewer: Container size:', containerRect);
        
        if (containerRect.width > 0 && containerRect.height > 0) {
          try {
            isInitializedRef.current = true; // Marquer comme initialisé
            networkRef.current = new Network(containerRef.current, { nodes, edges }, options);
            console.log('🔍 MindmapViewer: Réseau créé avec succès');
            
            // Configurer les événements immédiatement après création
            setupNetworkEvents();
            
            // Ajuster automatiquement la vue après création (sans déclencher de re-render)
            setTimeout(() => {
              if (networkRef.current) {
                networkRef.current.fit({
                  animation: {
                    duration: 500,
                    easingFunction: 'easeInOutQuad'
                  }
                });
                // Ne pas appeler setZoomLevel pour éviter les re-renders
                const scale = networkRef.current.getScale();
                console.log('🔍 MindmapViewer: Vue ajustée, zoom:', scale);
              }
            }, 100);
          } catch (error) {
            console.error('❌ MindmapViewer: Erreur lors de la création du réseau:', error);
            isInitializedRef.current = false; // Reset en cas d'erreur
          }
        } else {
          console.log('⚠️ MindmapViewer: Container pas prêt, retry dans 100ms');
          setTimeout(initializeNetwork, 100);
        }
      }
    };

    // Essayer immédiatement
    initializeNetwork();
    
    // Si ça ne marche pas, essayer avec un délai
    if (!networkRef.current) {
      setTimeout(initializeNetwork, 100);
    }

    return () => {
      if (networkRef.current) {
        console.log('🔍 MindmapViewer: Cleanup - destruction du réseau');
        isDestroyingRef.current = true; // Marquer comme destruction intentionnelle
        networkRef.current.destroy();
        networkRef.current = null;
        isInitializedRef.current = false; // Reset le flag
        isDestroyingRef.current = false; // Reset le flag de destruction
        initializationAttemptedRef.current = false; // Reset le flag de tentative
      }
    };
  }, []); // Dépendances vides = une seule fois au montage

  // Mettre à jour les données
  useEffect(() => {
    console.log('🔍 MindmapViewer: Données reçues:', mindmapData);
    
    // Protection contre les re-renders destructeurs
    if (isDestroyingRef.current) {
      console.log('⚠️ MindmapViewer: Destruction en cours, ignorer la mise à jour des données');
      return;
    }
    
    // Protection contre les mises à jour en boucle
    const dataString = JSON.stringify(mindmapData);
    if (lastDataRef.current === dataString) {
      console.log('⚠️ MindmapViewer: Données identiques, ignorer la mise à jour');
      return;
    }
    lastDataRef.current = dataString;
    
    // Collecter les infos de debug
    const debug = {
      hasData: !!mindmapData,
      hasNodes: !!(mindmapData && mindmapData.nodes),
      hasLinks: !!(mindmapData && mindmapData.links),
      nodesCount: mindmapData?.nodes?.length || 0,
      linksCount: mindmapData?.links?.length || 0,
      rawData: mindmapData,
      timestamp: new Date().toISOString()
    };
    setDebugInfo(debug);
    console.log('🔍 Debug Info:', debug);
    
    if (mindmapData && mindmapData.nodes && mindmapData.links) {
      console.log('🔍 MindmapViewer: Traitement des données...');
      const visNodes = mindmapData.nodes.map(node => ({
        id: node.id,
        label: node.label,
        color: {
          background: node.color || '#e1e5e9',
          border: node.color || '#666',
          highlight: {
            background: node.color || '#e1e5e9',
            border: '#3b82f6'
          }
        },
        size: node.size || 20,
        x: node.position?.x,
        y: node.position?.y,
        title: `${node.label}\nType: ${node.type}\n${node.object_reference ? `Référence: ${node.object_reference.type} (${node.object_reference.id})` : 'Aucune référence'}`,
        // Données personnalisées
        nodeType: node.type,
        objectReference: node.object_reference
      }));

      const visEdges = mindmapData.links.map(link => ({
        id: link.id,
        from: link.source,
        to: link.target,
        label: link.label || '',
        color: {
          color: link.color || '#666',
          highlight: '#3b82f6'
        },
        width: link.width || 2
      }));

      const newNodes = new DataSet(visNodes);
      const newEdges = new DataSet(visEdges);
      setNodes(newNodes);
      setEdges(newEdges);
      
      // Mettre à jour les refs
      nodesRef.current = newNodes;
      edgesRef.current = newEdges;
      
      // Mettre à jour le réseau si il existe
      if (networkRef.current) {
        console.log('🔍 MindmapViewer: Mise à jour du réseau...');
        networkRef.current.setData({ nodes: visNodes, edges: visEdges });
        
        // Ajuster la vue après mise à jour (sans déclencher de re-render)
        setTimeout(() => {
          if (networkRef.current) {
            networkRef.current.fit({
              animation: {
                duration: 500,
                easingFunction: 'easeInOutQuad'
              }
            });
            // Ne pas appeler setZoomLevel pour éviter les re-renders
            const scale = networkRef.current.getScale();
            console.log('🔍 MindmapViewer: Vue ajustée après mise à jour, zoom:', scale);
          }
        }, 100);
      } else {
        console.log('⚠️ MindmapViewer: Réseau non initialisé, forcer l\'initialisation...');
        // Forcer l'initialisation si le réseau n'existe pas
        setTimeout(() => {
          if (containerRef.current && !networkRef.current) {
            try {
              networkRef.current = new Network(containerRef.current, { nodes: visNodes, edges: visEdges }, options);
              console.log('🔍 MindmapViewer: Réseau créé après mise à jour des données');
              
              setTimeout(() => {
                if (networkRef.current) {
                  networkRef.current.fit({
                    animation: {
                      duration: 500,
                      easingFunction: 'easeInOutQuad'
                    }
                  });
                  // Ne pas appeler setZoomLevel pour éviter les re-renders
                  const scale = networkRef.current.getScale();
                  console.log('🔍 MindmapViewer: Vue ajustée après création tardive, zoom:', scale);
                }
              }, 100);
            } catch (error) {
              console.error('❌ MindmapViewer: Erreur lors de la création tardive:', error);
            }
          }
        }, 100);
      }
    } else {
      console.log('⚠️ MindmapViewer: Données invalides ou manquantes');
    }
  }, [mindmapData]);

  // Gérer le redimensionnement de la fenêtre
  useEffect(() => {
    const handleResize = () => {
      if (networkRef.current) {
        console.log('🔍 MindmapViewer: Redimensionnement détecté');
        setTimeout(() => {
          if (networkRef.current) {
            networkRef.current.redraw();
            networkRef.current.fit({
              animation: {
                duration: 300,
                easingFunction: 'easeInOutQuad'
              }
            });
          }
        }, 100);
      }
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  // Auto-refresh si le réseau n'est pas initialisé après un délai
  useEffect(() => {
    if (mindmapData && mindmapData.nodes && mindmapData.nodes.length > 0) {
      const autoRefreshTimer = setTimeout(() => {
        if (!networkRef.current && containerRef.current) {
          console.log('🔍 MindmapViewer: Auto-refresh déclenché');
          forceRefresh();
        }
      }, 1000); // Attendre 1 seconde

      return () => clearTimeout(autoRefreshTimer);
    }
  }, [mindmapData]);

  // Surveiller la disparition du réseau
  useEffect(() => {
    const checkNetwork = () => {
      if (networkRef.current) {
        // Vérifier si le réseau est toujours dans le DOM
        const container = containerRef.current;
        if (container && container.children.length === 0) {
          console.log('❌ MindmapViewer: Réseau disparu du DOM !');
          console.log('Container children:', container.children.length);
          console.log('Container rect:', container.getBoundingClientRect());
        }
      } else {
        console.log('⚠️ MindmapViewer: Réseau non initialisé lors du check');
      }
    };

    const interval = setInterval(checkNetwork, 500); // Vérifier toutes les 500ms
    return () => clearInterval(interval);
  }, []);

  // Debug des changements d'état (seulement si important)
  useEffect(() => {
    if (selectedNode) {
      console.log('🔍 MindmapViewer: Nœud sélectionné:', selectedNode.id);
    }
  }, [selectedNode]);

  // Sauvegarder les modifications
  const handleSave = () => {
    if (selectedNode && isEditing) {
      const updatedNodes = nodes.map(node => 
        node.id === selectedNode.id 
          ? { ...node, label: editValue }
          : node
      );
      setNodes(updatedNodes);
      
      // Mettre à jour les données parentes
      if (onUpdate) {
        const updatedMindmapData = {
          ...mindmapData,
          nodes: mindmapData.nodes.map(node => 
            node.id === selectedNode.id 
              ? { ...node, label: editValue }
              : node
          )
        };
        onUpdate(updatedMindmapData);
      }
      
      setIsEditing(false);
      setSelectedNode(null);
    }
  };

  // Annuler l'édition
  const handleCancel = () => {
    setIsEditing(false);
    setEditValue('');
    setSelectedNode(null);
  };

  // Ajouter une référence
  const handleAddReference = () => {
    if (selectedNode && onAddReference) {
      onAddReference({
        type: selectedNode.nodeType,
        id: selectedNode.id,
        label: selectedNode.label
      });
    }
  };

  // Ouvrir l'objet référencé
  const handleOpenReferencedObject = () => {
    if (selectedNode?.objectReference && onOpenDetail) {
      onOpenDetail(
        selectedNode.objectReference.type, 
        selectedNode.objectReference.id
      );
    }
  };

  // Supprimer un nœud
  const handleDeleteNode = () => {
    if (selectedNode && isEditable) {
      const updatedNodes = nodes.filter(node => node.id !== selectedNode.id);
      const updatedEdges = edges.filter(edge => 
        edge.from !== selectedNode.id && edge.to !== selectedNode.id
      );
      
      setNodes(updatedNodes);
      setEdges(updatedEdges);
      
      if (onUpdate) {
        const updatedMindmapData = {
          ...mindmapData,
          nodes: mindmapData.nodes.filter(node => node.id !== selectedNode.id),
          links: mindmapData.links.filter(link => 
            link.source !== selectedNode.id && link.target !== selectedNode.id
          )
        };
        onUpdate(updatedMindmapData);
      }
      
      setSelectedNode(null);
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Barre d'outils */}
      <div className="flex items-center justify-between p-3 bg-gray-50 border-b">
        <div className="flex items-center space-x-2">
          <h3 className="font-semibold text-gray-800">Mindmap</h3>
          
          {/* Indicateur d'état */}
          <div className="flex items-center space-x-1">
            <div className={`w-2 h-2 rounded-full ${
              networkRef.current ? 'bg-green-400' : 'bg-red-400'
            }`}></div>
            <span className="text-xs text-gray-500">
              {networkRef.current ? 'Réseau actif' : 'Réseau inactif'}
            </span>
          </div>
          {isEditable && (
            <div className="flex items-center space-x-1">
              <button
                onClick={() => setShowReferences(!showReferences)}
                className={`p-1 rounded ${showReferences ? 'bg-blue-100 text-blue-600' : 'text-gray-500'}`}
                title="Afficher/Masquer les références"
              >
                {showReferences ? <Eye className="w-4 h-4" /> : <EyeOff className="w-4 h-4" />}
              </button>
            </div>
          )}
          
          {/* Contrôles de zoom */}
          <div className="flex items-center space-x-1 ml-4">
            <button
              onClick={zoomOut}
              className="p-1 rounded text-gray-500 hover:bg-blue-100 hover:text-blue-600"
              title="Zoom arrière"
            >
              <ZoomOut className="w-4 h-4" />
            </button>
            
            <span className="text-xs text-gray-500 px-2">
              {Math.round(zoomLevel * 100)}%
            </span>
            
            <button
              onClick={zoomIn}
              className="p-1 rounded text-gray-500 hover:bg-blue-100 hover:text-blue-600"
              title="Zoom avant"
            >
              <ZoomIn className="w-4 h-4" />
            </button>
            
            <button
              onClick={fitToScreen}
              className="p-1 rounded text-gray-500 hover:bg-green-100 hover:text-green-600"
              title="Ajuster à l'écran"
            >
              <Maximize className="w-4 h-4" />
            </button>
            
            <button
              onClick={resetView}
              className="p-1 rounded text-gray-500 hover:bg-orange-100 hover:text-orange-600"
              title="Réinitialiser la vue"
            >
              <RotateCcw className="w-4 h-4" />
            </button>
          </div>

          {/* Boutons de diagnostic */}
          <div className="flex items-center space-x-1 ml-4">
            <button
              onClick={forceRefresh}
              className="p-1 rounded text-gray-500 hover:bg-blue-100 hover:text-blue-600"
              title="Forcer le refresh du réseau"
            >
              <RefreshCw className="w-4 h-4" />
            </button>
            
            <button
              onClick={fullDiagnostic}
              className="p-1 rounded text-gray-500 hover:bg-red-100 hover:text-red-600"
              title="Diagnostic complet"
            >
              <Activity className="w-4 h-4" />
            </button>
          </div>

          {/* Boutons de debug */}
          <div className="flex items-center space-x-1 ml-4">
            <button
              onClick={() => setViewMode(viewMode === 'visual' ? 'json' : 'visual')}
              className={`p-1 rounded ${viewMode === 'json' ? 'bg-green-100 text-green-600' : 'text-gray-500'}`}
              title="Basculer entre vue visuelle et JSON"
            >
              <Code className="w-4 h-4" />
            </button>
            
            <button
              onClick={() => {
                console.log('🔍 DEBUG COMPLET:', {
                  mindmapData,
                  debugInfo,
                  nodes: nodes.get(),
                  edges: edges.get(),
                  networkExists: !!networkRef.current,
                  zoomLevel,
                  containerSize: containerRef.current?.getBoundingClientRect()
                });
                alert('Debug info logged to console!');
              }}
              className="p-1 rounded text-gray-500 hover:bg-yellow-100 hover:text-yellow-600"
              title="Afficher les infos de debug dans la console"
            >
              <Bug className="w-4 h-4" />
            </button>
          </div>
        </div>
        
        {selectedNode && (
          <div className="flex items-center space-x-2">
            {selectedNode.objectReference && (
              <button
                onClick={handleOpenReferencedObject}
                className="flex items-center space-x-1 px-2 py-1 text-xs bg-green-100 text-green-700 rounded hover:bg-green-200"
                title="Ouvrir l'objet référencé"
              >
                <Link className="w-3 h-3" />
                <span>Ouvrir</span>
              </button>
            )}
            
            {isEditable && (
              <>
                <button
                  onClick={handleAddReference}
                  className="flex items-center space-x-1 px-2 py-1 text-xs bg-blue-100 text-blue-700 rounded hover:bg-blue-200"
                  title="Ajouter à la conversation"
                >
                  <Plus className="w-3 h-3" />
                  <span>Ajouter</span>
                </button>
                
                <button
                  onClick={handleDeleteNode}
                  className="flex items-center space-x-1 px-2 py-1 text-xs bg-red-100 text-red-700 rounded hover:bg-red-200"
                  title="Supprimer le nœud"
                >
                  <Trash2 className="w-3 h-3" />
                  <span>Supprimer</span>
                </button>
              </>
            )}
          </div>
        )}
      </div>

      {/* Zone d'édition */}
      {isEditing && selectedNode && (
        <div className="p-3 bg-yellow-50 border-b">
          <div className="flex items-center space-x-2">
            <Edit3 className="w-4 h-4 text-yellow-600" />
            <input
              type="text"
              value={editValue}
              onChange={(e) => setEditValue(e.target.value)}
              className="flex-1 px-2 py-1 border rounded text-sm"
              placeholder="Nouveau label..."
              autoFocus
            />
            <button
              onClick={handleSave}
              className="p-1 text-green-600 hover:bg-green-100 rounded"
              title="Sauvegarder"
            >
              <Save className="w-4 h-4" />
            </button>
            <button
              onClick={handleCancel}
              className="p-1 text-red-600 hover:bg-red-100 rounded"
              title="Annuler"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}

      {/* Informations du nœud sélectionné */}
      {selectedNode && !isEditing && (
        <div className="p-3 bg-blue-50 border-b">
          <div className="text-sm">
            <div className="font-medium text-blue-900">{selectedNode.label}</div>
            <div className="text-blue-700">
              Type: {selectedNode.nodeType}
              {selectedNode.objectReference && (
                <span className="ml-2">
                  • Référence: {selectedNode.objectReference.type} ({selectedNode.objectReference.id})
                </span>
              )}
            </div>
            {isEditable && (
              <div className="mt-1 text-xs text-blue-600">
                Double-cliquez pour éditer • Clic droit pour menu
              </div>
            )}
          </div>
        </div>
      )}

      {/* Canvas du réseau ou Vue JSON */}
      <div className="flex-1 relative">
        {viewMode === 'visual' ? (
          <>
            <div 
              ref={containerRef} 
              className="w-full h-full"
              style={{ minHeight: '400px' }}
            />
            
            {/* Légende */}
            {showReferences && (
              <div className="absolute top-4 right-4 bg-white p-3 rounded-lg shadow-lg border">
                <div className="text-xs font-medium text-gray-700 mb-2">Types de nœuds</div>
                <div className="space-y-1">
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 rounded-full bg-blue-400"></div>
                    <span className="text-xs">Projet</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 rounded-full bg-green-400"></div>
                    <span className="text-xs">Tâche</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 rounded-full bg-purple-400"></div>
                    <span className="text-xs">Événement</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 rounded-full bg-orange-400"></div>
                    <span className="text-xs">Personne</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 rounded-full bg-red-400"></div>
                    <span className="text-xs">Lieu</span>
                  </div>
                </div>
              </div>
            )}
          </>
        ) : (
          <div className="h-full overflow-auto p-4">
            <div className="space-y-4">
              {/* Infos de debug */}
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
                <h4 className="font-medium text-yellow-800 mb-2">🔍 Debug Info</h4>
                <div className="text-sm text-yellow-700 space-y-1">
                  <div>✅ Données reçues: {debugInfo.hasData ? 'Oui' : 'Non'}</div>
                  <div>✅ Nœuds présents: {debugInfo.hasNodes ? 'Oui' : 'Non'} ({debugInfo.nodesCount})</div>
                  <div>✅ Liens présents: {debugInfo.hasLinks ? 'Oui' : 'Non'} ({debugInfo.linksCount})</div>
                  <div>🕒 Timestamp: {debugInfo.timestamp}</div>
                  <div>🌐 Réseau vis.js: {networkRef.current ? 'Initialisé' : 'Non initialisé'}</div>
                </div>
              </div>
              
              {/* Données brutes */}
              <div className="bg-gray-50 border border-gray-200 rounded-lg p-3">
                <h4 className="font-medium text-gray-800 mb-2">📦 Données Brutes (mindmapData)</h4>
                <pre className="text-xs bg-white p-2 rounded border overflow-auto max-h-96">
                  {JSON.stringify(mindmapData, null, 2)}
                </pre>
              </div>
              
              {/* Nœuds vis.js */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                <h4 className="font-medium text-blue-800 mb-2">🔵 Nœuds vis.js</h4>
                <pre className="text-xs bg-white p-2 rounded border overflow-auto max-h-96">
                  {JSON.stringify(nodes.get(), null, 2)}
                </pre>
              </div>
              
              {/* Liens vis.js */}
              <div className="bg-green-50 border border-green-200 rounded-lg p-3">
                <h4 className="font-medium text-green-800 mb-2">🟢 Liens vis.js</h4>
                <pre className="text-xs bg-white p-2 rounded border overflow-auto max-h-96">
                  {JSON.stringify(edges.get(), null, 2)}
                </pre>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Instructions */}
      {!selectedNode && (
        <div className="p-3 bg-gray-50 border-t text-center">
          <div className="text-sm text-gray-600">
            {isEditable ? (
              <>Cliquez sur un nœud pour le sélectionner • Double-cliquez pour éditer • Clic droit pour menu</>
            ) : (
              <>Cliquez sur un nœud pour voir ses détails</>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default MindmapViewer;
