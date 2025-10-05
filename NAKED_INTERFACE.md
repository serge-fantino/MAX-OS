# 🎨 Interface Naked - Documentation

## 🎯 Concept : Interface Générique et Modulaire

L'interface a été conçue pour être **"naked"** (nue/épurée) et **générique** : une structure d'affichage uniforme pour tous les types d'objets (tâches, événements, projets, personnes, lieux), avec des composants réutilisables et une logique commune.

## 🏗️ Architecture

### Panneau de Gauche : **Contexte Masquable**

#### Fonctionnalités
- ✅ **Toggle button** : Bouton ◀/▶ pour masquer/afficher le panneau
- ✅ **Double action au click** :
  1. Filtre les résultats dans le panneau droit
  2. Ajoute automatiquement l'objet aux références de conversation
- ✅ **Feedback visuel** : Hover coloré selon le type d'objet
- ✅ **Instructions système** : Zone de texte persistante

#### States
```javascript
isOpen: true/false  // Panneau ouvert ou masqué
```

#### Comportement
```
Click sur un projet → Filtrage des tâches/events du projet
                    + Ajout du projet aux références Claude
                    + Badge [📁 Projet X ×] apparaît dans le chat
```

---

### Panneau de Droite : **Onglets Unifiés**

#### 4 Onglets
1. **✅ Tâches** : Affichage des tâches (mode interactif/LLM-driven)
2. **📅 Événements** : Calendrier hebdomadaire des événements
3. **📦 Objets** : Vue générique pour Projets/Personnes/Lieux
4. **🗺️ Carte** : Vue cartographique (placeholder)

#### Onglet "Objets" 📦

**Sélecteur de Type** :
```
[📁 Projets] [👤 Personnes] [📍 Lieux]
```
- 1 seul type actif à la fois
- Couleur selon le type (vert/orange/bleu)
- Chargement dynamique des données

**Barre de Recherche** :
- Filtre en temps réel sur nom/description/tags
- Placeholder dynamique selon le type sélectionné

**Grille d'Objets** :
- Format carte uniforme (comme tasks/events)
- 2 colonnes sur grands écrans
- Bouton 📎 au hover pour ajouter au contexte de conversation

---

## 🎨 Composants Génériques

### `ObjectCard` (dans `ObjectsPanel.jsx`)

**Format Uniforme** :
```
┌─────────────────────────────────────┐
│ [Icon] Nom de l'objet          📎  │
│ Description courte (2 lignes max)   │
│                                     │
│ 🎭 role / 📍 ville / status        │
│ #tag1 #tag2 #tag3 +2               │
└─────────────────────────────────────┘
```

**Adaptations par Type** :

| Type | Icône | Couleur | Détails spécifiques |
|------|-------|---------|---------------------|
| Project | 📁 | Vert | status (active/completed), tags |
| Person | 👤 | Orange | role, email, tags |
| Location | 📍 | Bleu | city, address |

**Interactions** :
- **Hover** : Ombre portée + bouton 📎 apparaît
- **Click sur 📎** : Ajoute l'objet aux références de conversation
- **Responsive** : Grid adaptatif (1-2 colonnes)

---

## 🔄 Flux de Données

### 1. Navigation et Filtrage

```
User click "Projet X" (panneau gauche)
    ↓
handleItemClick()
    ↓
onContextClick({ type: 'project', id: '...', label: '...' })
    ↓
setContextFilter() → Filtre les tâches/events dans le panneau droit
```

### 2. Ajout aux Références Conversationnelles

```
User click "Projet X" (panneau gauche ou onglet Objets)
    ↓
onAddReference({ type: 'project', id: '...', label: '...', data: {...} })
    ↓
setContextReferences([...prev, newRef])
    ↓
Badge [📁 Projet X ×] apparaît au-dessus de l'input
    ↓
Message envoyé à Claude avec les données complètes du projet
```

### 3. Requête à Claude

```
User: "quelles sont les tâches en retard ?"
      + [📁 Projet X] dans les références
    ↓
Backend charge les détails complets du Projet X
    ↓
Message enrichi envoyé à Claude:
    "quelles sont les tâches en retard ?
    
    📎 RÉFÉRENCES CONTEXTUELLES:
    🔗 PROJECT: Projet X
    {
      "id": "...",
      "name": "Projet X",
      "status": "active",
      ...
    }"
    ↓
Claude filtre automatiquement par project_id
```

---

## 💡 Cas d'Usage

### Scénario 1 : Gestion de Projet
```
1. Click "Refonte Site Web" (panneau gauche)
   → Badge [📁 Refonte Site Web ×] apparaît
   → Onglet "Tâches" filtre les tâches du projet

2. Demander : "Quelles sont les tâches en retard ?"
   → Claude utilise automatiquement le project_id

3. Demander : "Planifie une réunion de suivi"
   → Claude crée un événement lié au projet

4. Aller dans l'onglet "Objets" → "Personnes"
   → Voir toutes les personnes impliquées
   → Click 📎 sur une personne pour l'ajouter au contexte
```

### Scénario 2 : Planification Multi-Objets
```
1. Onglet "Objets" → "Lieux"
2. Click 📎 sur "Bureau Paris"
   → Badge [📍 Bureau Paris ×]

3. Onglet "Objets" → "Personnes"
4. Click 📎 sur "Jean Dupont"
   → Badge [👤 Jean Dupont ×]

5. Demander : "Planifie un meeting avec Jean à Paris la semaine prochaine"
   → Claude utilise les deux références (lieu + personne)
```

### Scénario 3 : Exploration et Découverte
```
1. Onglet "Objets" → "Projets"
2. Barre de recherche : "site web"
   → Filtre en temps réel

3. Click 📎 sur un projet intéressant
4. Demander : "Décris-moi ce projet"
   → Claude a toutes les infos (description, status, tags, etc.)
```

---

## 🎨 Design System

### Couleurs par Type

```css
/* Project */
bg: #dcfce7  (green-100)
border: #86efac  (green-300)
text: #14532d  (green-900)

/* Person */
bg: #fed7aa  (orange-100)
border: #fdba74  (orange-300)
text: #7c2d12  (orange-900)

/* Location */
bg: #dbeafe  (blue-100)
border: #93c5fd  (blue-300)
text: #1e3a8a  (blue-900)

/* Event */
bg: #e9d5ff  (purple-100)
border: #c084fc  (purple-300)
text: #581c87  (purple-900)

/* Task */
bg: #dbeafe  (blue-100)
border: #60a5fa  (blue-300)
text: #1e3a8a  (blue-900)
```

### Iconographie

| Element | Icône | Signification |
|---------|-------|---------------|
| Projet | 📁 | Dossier/Organisation |
| Personne | 👤 | Contact/Collaborateur |
| Lieu | 📍 | Localisation |
| Événement | 📅 | Calendrier |
| Tâche | ✅ | Action à faire |
| Référence | 📎 | Lien contextuel |
| Ajouter au contexte | 🔗 | Bouton d'action |

### Spacing & Layout

```
Card padding: 12px (p-3)
Gap entre cartes: 12px (gap-3)
Border radius: 8px (rounded-lg)
Border width: 2px (border-2)
```

---

## 🚀 Avantages de l'Approche "Naked"

### 1. **Cohérence Visuelle**
- Même format de carte pour tous les types d'objets
- Couleurs codifiées par type
- Interactions uniformes

### 2. **Extensibilité**
- Ajouter un nouveau type d'objet = ajouter une entrée dans le switch
- Pas besoin de créer un nouveau composant complet
- Réutilisation du code existant

### 3. **Apprentissage Rapide**
- Utilisateur comprend immédiatement le fonctionnement
- Pas de surprise : tout fonctionne pareil
- Mental model unifié

### 4. **Maintenance Facile**
- Un seul composant à maintenir (`ObjectCard`)
- Modifications centralisées
- Moins de duplication de code

### 5. **Performance**
- Chargement à la demande (par type)
- Filtrage côté client (rapide)
- Pagination potentielle future

---

## 🔮 Évolutions Futures

### À Court Terme
- [ ] Pagination pour les grandes listes
- [ ] Tri (par nom, date, status)
- [ ] Actions bulk (sélection multiple)
- [ ] Export CSV/JSON

### À Moyen Terme
- [ ] Vue liste vs grille (toggle)
- [ ] Favoris/épinglés en haut
- [ ] Drag & drop pour créer des relations
- [ ] Preview au hover (modal)

### À Long Terme
- [ ] Vue graphe de relations
- [ ] Timeline des modifications
- [ ] Suggestions intelligentes
- [ ] Templates de cartes custom

---

## 📊 Métriques d'Usage

### Indicateurs Clés
- Nombre de clicks sur 📎 (adoption des références)
- Type d'objet le plus consulté
- Taux d'utilisation du panneau masquable
- Requêtes Claude avec vs sans références

### Optimisations Basées sur les Données
- Pré-charger les objets fréquemment utilisés
- Auto-suggestion de références pertinentes
- Raccourcis clavier pour navigation rapide

---

## 🎓 Guide Utilisateur

### Pour Démarrer
1. **Ouvrir le panneau de gauche** (si masqué)
2. **Explorer les objets** dans "Contexte" ou onglet "Objets"
3. **Cliquer sur un objet** → Ajout automatique aux références
4. **Poser une question** → Claude utilise le contexte

### Bonnes Pratiques
- ✅ Utiliser 1-3 références max par question
- ✅ Retirer les références obsolètes (click sur ×)
- ✅ Masquer le panneau gauche pour plus d'espace
- ✅ Combiner filtrage + références pour précision maximale

### Raccourcis (à venir)
- `Cmd+K` : Focus sur la recherche
- `Cmd+1/2/3/4` : Switcher d'onglet
- `Cmd+B` : Toggle panneau gauche

---

## 🛠️ Configuration Technique

### Props de `ObjectsPanel`
```jsx
<ObjectsPanel 
  onAddReference={(ref) => {}}  // Callback pour ajouter aux références
/>
```

### Props de `ContextPanel`
```jsx
<ContextPanel 
  onContextClick={(filter) => {}}      // Filtrage panneau droit
  onAddReference={(ref) => {}}         // Ajout aux références
/>
```

### Structure d'une Référence
```javascript
{
  type: 'project',           // Type d'objet
  id: 'uuid-123',           // ID Weaviate
  label: 'Projet X',        // Label affiché
  data: {                   // Données complètes (optionnel)
    name: 'Projet X',
    description: '...',
    status: 'active',
    tags: ['web', 'urgent']
  }
}
```

---

## 📝 Résumé

L'interface "naked" transforme l'expérience utilisateur en :
- **Simplifiant** l'interaction (tout fonctionne pareil)
- **Unifiant** l'affichage (format carte générique)
- **Contextualisant** la conversation (références automatiques)
- **Optimisant** l'espace (panneau masquable)
- **Facilitant** l'exploration (onglet Objets dédié)

Une interface épurée, cohérente et puissante ! 🎨✨

