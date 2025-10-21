import React, { useEffect, useRef, useState } from 'react';
import { Network } from 'vis-network';
import { DataSet } from 'vis-data';

const VisTest = () => {
  const networkRef = useRef(null);
  const containerRef = useRef(null);
  const [status, setStatus] = useState('Initialisation...');

  useEffect(() => {
    console.log('🔍 VisTest: Début du test...');
    setStatus('Création du réseau...');

    // Données de test simples
    const nodes = new DataSet([
      { id: 1, label: 'Nœud 1', color: '#ff6b6b' },
      { id: 2, label: 'Nœud 2', color: '#4ecdc4' },
      { id: 3, label: 'Nœud 3', color: '#45b7d1' }
    ]);

    const edges = new DataSet([
      { id: 1, from: 1, to: 2 },
      { id: 2, from: 2, to: 3 }
    ]);

    const options = {
      nodes: {
        shape: 'dot',
        size: 20,
        font: { size: 14, color: '#333' }
      },
      edges: {
        width: 2,
        color: { color: '#666' }
      },
      physics: {
        enabled: true,
        stabilization: { iterations: 100 }
      }
    };

    if (containerRef.current) {
      try {
        console.log('🔍 VisTest: Container trouvé, création du réseau...');
        networkRef.current = new Network(containerRef.current, { nodes, edges }, options);
        
        networkRef.current.on('stabilizationIterationsDone', () => {
          console.log('🔍 VisTest: Stabilisation terminée');
          setStatus('Réseau créé avec succès !');
        });

        networkRef.current.on('stabilizationFailed', () => {
          console.log('⚠️ VisTest: Stabilisation échouée');
          setStatus('Réseau créé mais stabilisation échouée');
        });

        console.log('🔍 VisTest: Réseau créé');
        setStatus('Réseau créé, stabilisation en cours...');
        
      } catch (error) {
        console.error('❌ VisTest: Erreur:', error);
        setStatus(`Erreur: ${error.message}`);
      }
    } else {
      console.error('❌ VisTest: Container non trouvé');
      setStatus('Erreur: Container non trouvé');
    }

    return () => {
      if (networkRef.current) {
        networkRef.current.destroy();
        networkRef.current = null;
      }
    };
  }, []);

  return (
    <div className="p-4">
      <h3 className="text-lg font-semibold mb-4">Test vis.js</h3>
      <div className="mb-4">
        <div className={`px-3 py-2 rounded ${
          status.includes('Erreur') ? 'bg-red-100 text-red-700' :
          status.includes('succès') ? 'bg-green-100 text-green-700' :
          'bg-blue-100 text-blue-700'
        }`}>
          Status: {status}
        </div>
      </div>
      <div 
        ref={containerRef} 
        className="w-full h-96 border border-gray-300 rounded"
        style={{ minHeight: '400px' }}
      />
      <div className="mt-4 text-sm text-gray-600">
        <p>Ce test vérifie si vis.js fonctionne correctement.</p>
        <p>Vous devriez voir 3 nœuds colorés avec 2 liens entre eux.</p>
      </div>
    </div>
  );
};

export default VisTest;


