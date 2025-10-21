# 🎯 Diagnostic du Bug de Hover

## 🐛 **Problème Identifié**

**Le mindmap disparaît au simple hover sur un nœud !**

### **🔍 Symptômes Observés :**
1. **Mindmap s'affiche** ✅ : L'initialisation fonctionne
2. **Hover sur nœud** → Bordure grise apparaît ✅
3. **Quelques secondes après** → Tout disparaît ❌
4. **Pas besoin de cliquer** → Le hover suffit à déclencher le bug

## 🔍 **Hypothèses de Causes**

### **1. Physique de vis.js**
- **Stabilisation** : La physique continue après l'initialisation
- **Recalcul** : Les forces physiques recalculent les positions
- **Disparition** : Les nœuds sortent du viewport ou deviennent invisibles

### **2. Re-render Destructeur**
- **Hover déclenche un setState** : Quelque part dans le code
- **Re-render complet** : Le composant se re-rend
- **Destruction du réseau** : Le réseau est détruit et recréé
- **Timing** : Le recréation échoue ou prend du temps

### **3. Événements de vis.js**
- **Hover events** : Déclenchent des callbacks
- **Callbacks problématiques** : Modifient l'état du composant
- **Cascade d'effets** : Effets en chaîne qui détruisent le réseau

### **4. Problème de Timing**
- **Initialisation incomplète** : Le réseau n'est pas complètement stable
- **Hover prématuré** : Hover avant que le réseau soit prêt
- **Crash silencieux** : vis.js plante sans erreur visible

## 🛠️ **Corrections Appliquées**

### **🔧 1. Désactivation de la Physique**

#### **🎯 Test :**
```javascript
physics: {
  enabled: false, // Désactiver temporairement la physique
  stabilization: { 
    iterations: 100,
    updateInterval: 50,
    onlyDynamicEdges: false,
    fit: true
  }
}
```

#### **🎯 Objectif :**
- **Éliminer la physique** comme cause possible
- **Nœuds statiques** : Pas de mouvement automatique
- **Stabilité garantie** : Les positions ne changent pas

### **🔧 2. Logs de Debug Avancés**

#### **🎯 Événements de Hover :**
```javascript
networkRef.current.on('hoverNode', (params) => {
  console.log('🔍 MindmapViewer: Hover sur nœud:', params.node);
});

networkRef.current.on('blurNode', (params) => {
  console.log('🔍 MindmapViewer: Blur sur nœud:', params.node);
});
```

#### **🎯 Détection de Destruction :**
```javascript
// Détecter si le réseau est détruit
const originalDestroy = networkRef.current.destroy;
networkRef.current.destroy = function() {
  console.log('❌ MindmapViewer: RÉSEAU DÉTRUIT !');
  console.trace('Stack trace de la destruction:');
  return originalDestroy.call(this);
};
```

#### **🎯 Surveillance Continue :**
```javascript
// Surveiller la disparition du réseau
const checkNetwork = () => {
  if (networkRef.current) {
    const container = containerRef.current;
    if (container && container.children.length === 0) {
      console.log('❌ MindmapViewer: Réseau disparu du DOM !');
    }
  }
};
setInterval(checkNetwork, 500);
```

### **🔧 3. Protection contre les Re-renders**

#### **🎯 Flag d'Initialisation :**
```javascript
const isInitializedRef = useRef(false);

// Protection contre les initialisations multiples
if (containerRef.current && !networkRef.current && !isInitializedRef.current) {
  isInitializedRef.current = true;
  // Créer le réseau
}
```

#### **🎯 Timestamps :**
```javascript
console.log('🔍 MindmapViewer: Initialisation du réseau', { 
  timestamp: new Date().toISOString()
});
```

## 🧪 **Plan de Test**

### **📋 Test 1 : Physique Désactivée**
1. **Ouvrir une mindmap** → Vérifier qu'elle s'affiche
2. **Hover sur un nœud** → Vérifier la bordure grise
3. **Attendre 5 secondes** → Vérifier si elle disparaît
4. **Résultat attendu** : Mindmap reste stable

### **📋 Test 2 : Logs de Debug**
1. **Ouvrir F12** → Console
2. **Hover sur nœud** → Chercher les logs :
   - `🔍 Hover sur nœud:`
   - `🔍 Blur sur nœud:`
3. **Si disparition** → Chercher :
   - `❌ RÉSEAU DÉTRUIT !`
   - `❌ Réseau disparu du DOM !`

### **📋 Test 3 : Stack Trace**
1. **Si destruction détectée** → Regarder la stack trace
2. **Identifier la fonction** qui appelle `destroy()`
3. **Tracer la cause** du re-render destructeur

## 🎯 **Résultats Attendus**

### **✅ Si Physique était le Problème :**
- **Mindmap stable** : Pas de disparition au hover
- **Nœuds statiques** : Pas de mouvement automatique
- **Hover fonctionne** : Bordure grise sans problème

### **✅ Si Re-render était le Problème :**
- **Logs de destruction** : Stack trace visible
- **Cause identifiée** : Fonction responsable trouvée
- **Correction possible** : Éviter le re-render destructeur

### **✅ Si Événements étaient le Problème :**
- **Logs de hover** : Événements visibles
- **Callbacks problématiques** : Identifiés dans les logs
- **Correction possible** : Modifier les callbacks

## 🔍 **Prochaines Étapes**

### **📊 Si le problème persiste :**
1. **Analyser les logs** : Stack trace de destruction
2. **Identifier la cause** : Re-render, événement, ou autre
3. **Correction ciblée** : Solution spécifique au problème

### **📊 Si le problème est résolu :**
1. **Réactiver la physique** : Avec configuration optimisée
2. **Test progressif** : Vérifier que ça reste stable
3. **Configuration finale** : Physique stable et performante

## 🎉 **Résultat Attendu**

**Avec la physique désactivée, le hover ne devrait plus faire disparaître la mindmap !** 🎉

- ✅ **Hover stable** : Bordure grise sans disparition
- ✅ **Nœuds statiques** : Pas de mouvement automatique
- ✅ **Logs détaillés** : Informations complètes sur les événements
- ✅ **Diagnostic précis** : Cause du problème identifiée

**Testez maintenant le hover sur un nœud et dites-moi ce que vous observez !** 🎯


