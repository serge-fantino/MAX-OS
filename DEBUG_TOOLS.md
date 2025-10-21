# 🔧 Outils de Debug pour Mindmaps

## 🎯 **Objectif**

Créer des outils de diagnostic pour identifier et résoudre les problèmes d'affichage des mindmaps, notamment quand l'affichage vis.js ne fonctionne pas.

## 🛠️ **Outils Créés**

### **1. Vue JSON Brute dans MindmapViewer**

#### **🔧 Fonctionnalités :**
- **Bouton Code** : Basculer entre vue visuelle et JSON
- **Affichage des données brutes** : Voir exactement ce qui est reçu
- **Infos de debug** : Status des données et du réseau vis.js
- **Nœuds et liens vis.js** : Voir la transformation des données

#### **📍 Localisation :**
```javascript
// Dans MindmapViewer.jsx
const [viewMode, setViewMode] = useState('visual'); // 'visual' ou 'json'
```

#### **🎨 Interface :**
- **Bouton Code** : Icône `Code` dans la barre d'outils
- **Vue JSON** : Affichage structuré avec sections colorées
- **Debug Info** : Status en temps réel des données

### **2. Panneau de Debug Dédié**

#### **🔧 Fonctionnalités :**
- **Test API** : Vérifier la connectivité avec l'API
- **Status général** : Vue d'ensemble de l'état des données
- **Types de données** : Vérifier les types JavaScript
- **Actions de debug** : Logs détaillés dans la console

#### **📍 Localisation :**
```javascript
// Nouveau composant : MindmapDebugPanel.jsx
// Accessible via bouton "Debug" dans MindmapsPanel
```

#### **🎨 Interface :**
- **Bouton Debug** : Icône `Bug` dans la barre d'outils
- **Panneau dédié** : Vue complète des informations de debug
- **Test API** : Bouton pour tester la connectivité

### **3. Logs de Debug Améliorés**

#### **🔧 Fonctionnalités :**
- **Logs structurés** : Informations détaillées à chaque étape
- **Timestamps** : Horodatage des événements
- **Types de données** : Vérification des types JavaScript
- **Status vis.js** : État du réseau et des données

#### **📍 Localisation :**
```javascript
// Dans MindmapViewer.jsx
console.log('🔍 MindmapViewer: Données reçues:', mindmapData);
console.log('🔍 Debug Info:', debug);

// Dans MindmapsPanel.jsx
console.log('🔍 MindmapsPanel: Mindmap sélectionnée:', mindmap);
console.log('🔍 MindmapsPanel: mindmap_data:', mindmap.mindmap_data);
```

## 🎯 **Comment Utiliser les Outils**

### **🔍 1. Diagnostic Rapide**

1. **Ouvrir une mindmap** depuis la liste
2. **Cliquer sur l'icône Code** dans la barre d'outils
3. **Vérifier les infos de debug** :
   - ✅ Données reçues: Oui/Non
   - ✅ Nœuds présents: Oui/Non (nombre)
   - ✅ Liens présents: Oui/Non (nombre)
   - 🌐 Réseau vis.js: Initialisé/Non initialisé

### **🔍 2. Diagnostic Approfondi**

1. **Cliquer sur le bouton "Debug"** dans la liste des mindmaps
2. **Utiliser le panneau de debug** :
   - **Tester l'API** : Vérifier la connectivité
   - **Voir les données brutes** : JSON complet
   - **Vérifier les types** : Types JavaScript
   - **Logs détaillés** : Informations complètes

### **🔍 3. Debug Console**

1. **Ouvrir la console** du navigateur (F12)
2. **Rechercher les logs** avec `🔍` :
   - `🔍 MindmapViewer: Données reçues:`
   - `🔍 MindmapsPanel: Mindmap sélectionnée:`
   - `🔍 Debug Info:`

## 🐛 **Problèmes Courants et Solutions**

### **❌ Problème : Mindmap vide**

#### **🔍 Diagnostic :**
```javascript
// Vérifier dans la vue JSON :
{
  "hasData": false,  // ❌ Pas de données
  "hasNodes": false, // ❌ Pas de nœuds
  "nodesCount": 0    // ❌ 0 nœuds
}
```

#### **✅ Solutions :**
1. **Vérifier l'API** : Tester la connectivité
2. **Vérifier les données** : Regarder le JSON brut
3. **Vérifier la sérialisation** : Données stockées correctement ?

### **❌ Problème : Réseau vis.js non initialisé**

#### **🔍 Diagnostic :**
```javascript
// Vérifier dans la vue JSON :
{
  "networkExists": false, // ❌ Réseau non créé
  "visNodesCount": 0      // ❌ Pas de nœuds vis.js
}
```

#### **✅ Solutions :**
1. **Vérifier le container** : Élément DOM présent ?
2. **Vérifier les données** : Nœuds et liens valides ?
3. **Vérifier vis.js** : Bibliothèque chargée ?

### **❌ Problème : Données mal formatées**

#### **🔍 Diagnostic :**
```javascript
// Vérifier les types :
{
  "dataType": "string",    // ❌ Devrait être "object"
  "nodesType": "undefined" // ❌ Nœuds manquants
}
```

#### **✅ Solutions :**
1. **Vérifier la sérialisation** : JSON.parse() nécessaire ?
2. **Vérifier l'API** : Données retournées correctement ?
3. **Vérifier le schéma** : Structure attendue ?

## 📊 **Exemple de Debug Info**

```javascript
{
  "hasData": true,
  "hasNodes": true,
  "hasLinks": true,
  "nodesCount": 3,
  "linksCount": 2,
  "dataType": "object",
  "nodesType": "object",
  "linksType": "object",
  "networkExists": true,
  "visNodesCount": 3,
  "visEdgesCount": 2,
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

## 🚀 **Avantages**

### **✅ Diagnostic Rapide**
- **Vue JSON** : Voir les données instantanément
- **Status visuel** : Indicateurs colorés clairs
- **Logs structurés** : Informations organisées

### **✅ Debug Approfondi**
- **Panneau dédié** : Outils complets de diagnostic
- **Test API** : Vérification de la connectivité
- **Types de données** : Validation des formats

### **✅ Maintenance Facile**
- **Logs commentés** : Facilement réactivables
- **Interface intuitive** : Boutons clairs
- **Documentation** : Guide d'utilisation

## 🎉 **Résultat**

**Maintenant vous avez tous les outils pour diagnostiquer les problèmes d'affichage des mindmaps !** 🎉

- ✅ **Vue JSON** : Voir les données brutes
- ✅ **Panneau de debug** : Outils complets
- ✅ **Logs détaillés** : Informations complètes
- ✅ **Interface intuitive** : Facile à utiliser

**Plus de mystère sur les problèmes d'affichage !** 🔧


