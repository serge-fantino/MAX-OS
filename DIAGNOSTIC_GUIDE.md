# 🔍 Guide de Diagnostic Complet pour Mindmaps

## 🚨 **Problème : Mindmap ne s'affiche pas**

Si la mindmap ne s'affiche pas, voici un guide de diagnostic étape par étape.

## 🛠️ **Outils de Diagnostic Disponibles**

### **🔧 1. Indicateur d'État Visuel**
Dans la barre d'outils du MindmapViewer, vous verrez :
- **🟢 "Réseau actif"** : Le réseau vis.js est initialisé
- **🔴 "Réseau inactif"** : Le réseau n'est pas initialisé

### **🔧 2. Boutons de Diagnostic**
- **🔄 Refresh** : Force la recréation du réseau
- **📊 Activity** : Diagnostic complet avec alert
- **📄 Code** : Vue JSON des données
- **🐛 Bug** : Logs détaillés dans la console

### **🔧 3. Panneau de Debug Dédié**
- **Bouton "Debug"** dans la liste des mindmaps
- **Test vis.js** : Vérifier si la bibliothèque fonctionne
- **Test API** : Vérifier la connectivité

## 🔍 **Étapes de Diagnostic**

### **📋 Étape 1 : Vérifier l'État du Réseau**

1. **Ouvrir une mindmap** depuis la liste
2. **Regarder l'indicateur** dans la barre d'outils :
   - 🟢 Vert = Réseau OK
   - 🔴 Rouge = Problème réseau

### **📋 Étape 2 : Diagnostic Rapide**

1. **Cliquer sur l'icône 📊 (Activity)**
2. **Vérifier l'alert** qui s'affiche :
   ```
   Container: OK/MISSING
   Network: OK/MISSING  
   Nodes: X
   Edges: Y
   ```

### **📋 Étape 3 : Vérifier les Données**

1. **Cliquer sur l'icône 📄 (Code)**
2. **Vérifier les sections** :
   - **Debug Info** : Status des données
   - **Données Brutes** : JSON complet
   - **Nœuds vis.js** : Transformation des données

### **📋 Étape 4 : Test vis.js**

1. **Aller dans le panneau Debug** (bouton "Debug")
2. **Cliquer sur "Tester vis.js"**
3. **Vérifier** si 3 nœuds colorés s'affichent

### **📋 Étape 5 : Logs Console**

1. **Ouvrir F12** (Console)
2. **Rechercher les logs** avec `🔍` :
   - `🔍 MindmapViewer: Données reçues:`
   - `🔍 MindmapViewer: Initialisation du réseau`
   - `🔍 MindmapViewer: Réseau créé avec succès`

## 🐛 **Problèmes Courants et Solutions**

### **❌ Problème 1 : Container MISSING**

#### **🔍 Symptômes :**
- Indicateur rouge "Réseau inactif"
- Diagnostic : "Container: MISSING"

#### **✅ Solutions :**
1. **Vérifier le CSS** : Le container a-t-il une taille ?
2. **Vérifier le DOM** : L'élément existe-t-il ?
3. **Utiliser Force Refresh** : Bouton 🔄

#### **🔧 Code de vérification :**
```javascript
// Dans la console
const container = document.querySelector('[ref="containerRef"]');
console.log('Container:', container);
console.log('Size:', container?.getBoundingClientRect());
```

### **❌ Problème 2 : Network MISSING**

#### **🔍 Symptômes :**
- Indicateur rouge "Réseau inactif"
- Diagnostic : "Network: MISSING"

#### **✅ Solutions :**
1. **Vérifier vis.js** : La bibliothèque est-elle chargée ?
2. **Vérifier les données** : Y a-t-il des nœuds ?
3. **Utiliser Force Refresh** : Bouton 🔄

#### **🔧 Code de vérification :**
```javascript
// Dans la console
console.log('vis.js loaded:', typeof Network !== 'undefined');
console.log('Nodes:', nodes.length);
console.log('Edges:', edges.length);
```

### **❌ Problème 3 : Données Vides**

#### **🔍 Symptômes :**
- Diagnostic : "Nodes: 0, Edges: 0"
- Vue JSON vide

#### **✅ Solutions :**
1. **Vérifier l'API** : Les données arrivent-elles ?
2. **Vérifier la sérialisation** : JSON.parse nécessaire ?
3. **Créer une mindmap** depuis le LLM

#### **🔧 Code de vérification :**
```javascript
// Dans la console
console.log('mindmapData:', mindmapData);
console.log('Type:', typeof mindmapData);
console.log('Parsed:', JSON.parse(mindmapData));
```

### **❌ Problème 4 : vis.js Ne Fonctionne Pas**

#### **🔍 Symptômes :**
- Test vis.js échoue
- Erreurs dans la console

#### **✅ Solutions :**
1. **Vérifier l'import** : vis.js est-il installé ?
2. **Vérifier la version** : Compatibilité ?
3. **Recharger la page** : Cache ?

#### **🔧 Code de vérification :**
```javascript
// Dans la console
console.log('vis-network version:', require('vis-network/package.json').version);
```

## 🚀 **Actions Correctives**

### **🔧 1. Force Refresh**
```
1. Cliquer sur 🔄 (Refresh)
2. Attendre la recréation
3. Vérifier l'indicateur
```

### **🔧 2. Reset Complet**
```
1. Fermer la mindmap
2. Recharger la page (F5)
3. Rouvrir la mindmap
```

### **🔧 3. Test Isolé**
```
1. Aller dans Debug
2. Cliquer "Tester vis.js"
3. Vérifier si ça marche
```

### **🔧 4. Diagnostic Complet**
```
1. Cliquer sur 📊 (Activity)
2. Ouvrir F12 (Console)
3. Analyser les logs
```

## 📊 **Exemple de Diagnostic Réussi**

```javascript
{
  "timestamp": "2024-01-15T10:30:00.000Z",
  "container": {
    "exists": true,
    "size": { "width": 800, "height": 600 },
    "visible": true
  },
  "network": {
    "exists": true,
    "scale": 0.8,
    "position": { "x": 0, "y": 0 }
  },
  "data": {
    "nodesCount": 3,
    "edgesCount": 2,
    "mindmapData": { "nodes": [...], "links": [...] }
  }
}
```

## 🎯 **Checklist de Diagnostic**

### **✅ Vérifications de Base :**
- [ ] Indicateur réseau vert
- [ ] Container existe et a une taille
- [ ] Données présentes (nodes > 0)
- [ ] vis.js chargé
- [ ] Pas d'erreurs console

### **✅ Vérifications Avancées :**
- [ ] Test vis.js fonctionne
- [ ] API répond correctement
- [ ] Données correctement formatées
- [ ] Réseau initialisé
- [ ] Vue ajustée automatiquement

## 🆘 **En Cas d'Échec**

Si rien ne fonctionne :

1. **Screenshot** de la console (F12)
2. **Logs complets** avec 📊 (Activity)
3. **Résultat du test vis.js**
4. **Version du navigateur**
5. **Erreurs réseau** (onglet Network)

## 🎉 **Résultat Attendu**

Après diagnostic et correction :
- ✅ **Indicateur vert** "Réseau actif"
- ✅ **Mindmap visible** avec nœuds et liens
- ✅ **Navigation fluide** avec zoom
- ✅ **Pas d'erreurs** dans la console

**La mindmap devrait maintenant s'afficher correctement !** 🎉


