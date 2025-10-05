# 🎯 Mode Interactif - Tâches du Contexte

## Vue d'ensemble

Le mode interactif affiche **uniquement les tâches mentionnées par Claude** dans ses réponses. C'est un affichage contextuel et intelligent qui s'adapte à la conversation.

## Fonctionnement

### 1. Format des réponses de Claude

Claude est configuré pour **toujours** mentionner les tâches avec leur ID au format :
```markdown
**Titre de la tâche** [TASK:uuid]
```

**Exemples** :
- "J'ai créé la tâche **Appeler Marie** [TASK:abc-123-def] pour demain."
- "Tu as 3 tâches urgentes aujourd'hui :
  - **Réunion équipe** [TASK:111-222-333]
  - **Préparer présentation** [TASK:444-555-666]
  - **Envoyer rapport** [TASK:777-888-999]"

### 2. Extraction automatique

Le backend :
1. **Parse la réponse** de Claude avec regex `\[TASK:([^\]]+)\]`
2. **Extrait tous les IDs** de tâches mentionnés
3. **Récupère les tâches complètes** depuis Weaviate
4. **Renvoie au frontend** uniquement ces tâches

### 3. Affichage dans l'UI

La zone 3 (Tâches du contexte) affiche :
- ✅ Les tâches **créées** dans la conversation
- ✅ Les tâches **retournées** par une recherche
- ✅ Les tâches **modifiées** ou **mentionnées**
- ❌ PAS toutes les tâches de la base

## Avantages

### 🎯 Pertinence
Seules les tâches **pertinentes** pour la conversation en cours sont affichées.

### 🧠 Contextuel
L'affichage s'adapte naturellement :
- "Qu'est-ce que j'ai aujourd'hui ?" → Tâches du jour
- "Montre-moi mes tâches urgentes" → Tâches urgentes
- "J'ai créé 2 nouvelles tâches" → Ces 2 tâches

### ⚡ Réactif
Mise à jour automatique après chaque interaction :
- Création → tâche affichée
- Recherche → résultats affichés
- Modification → tâche mise à jour
- Suppression → tâche retirée

## Rendu Markdown

Les réponses de Claude sont **formatées en Markdown** :

- **Gras** pour les titres de tâches
- *Italique* pour l'emphase
- Listes à puces pour énumérer
- `Code` pour les références techniques
- [TASK:id] stylisé spécialement

**Exemple de rendu** :
```
J'ai créé 2 tâches pour toi :

1. **Appeler Marie** [TASK:abc] - priorité haute
   📅 Demain à 10h

2. **Préparer réunion** [TASK:def] - priorité normale
   📅 Vendredi
```

## Architecture technique

### Backend (api_server.py)

```python
# Après la réponse de Claude
task_ids = extract_task_ids(response)  # ["abc-123", "def-456"]

# Récupération des tâches complètes
tasks_context = []
for task_id in task_ids:
    task = weaviate_client.get_task_by_id(task_id)
    tasks_context.append(task)

# Réponse API
return {
    "response": response,        # Texte avec Markdown
    "tasks": tasks_context,      # Tâches du contexte
    "task_ids": task_ids         # IDs bruts
}
```

### Frontend (TasksPanel.jsx)

```jsx
// Mode interactif unique
useEffect(() => {
  // Mettre à jour quand les tâches changent
  if (tasks && tasks.length >= 0) {
    setAllTasks(tasks)  // Afficher uniquement les tâches du contexte
  }
}, [tasks])
```

### Frontend (ChatPanel.jsx)

```jsx
// Rendu Markdown avec react-markdown
<ReactMarkdown remarkPlugins={[remarkGfm]}>
  {msg.content}
</ReactMarkdown>
```

## Exemples d'usage

### Création de tâche

**Utilisateur** : "Crée une tâche pour appeler Marie demain"

**Claude** : 
> J'ai créé la tâche **Appeler Marie** [TASK:abc-123] pour demain 10h.

**Zone 3** :
```
┌─────────────────────────┐
│ Appeler Marie           │
│ 📅 Demain 10h          │
│ 🔴 Priorité normale     │
└─────────────────────────┘
```

### Recherche de tâches

**Utilisateur** : "Qu'est-ce que j'ai d'urgent ?"

**Claude** :
> Tu as **2 tâches urgentes** :
> 
> 1. **Finir le rapport** [TASK:def-456] - aujourd'hui
> 2. **Call client** [TASK:ghi-789] - demain matin

**Zone 3** :
```
┌─────────────────────────┐  ┌─────────────────────────┐
│ Finir le rapport        │  │ Call client             │
│ 📅 Aujourd'hui          │  │ 📅 Demain matin         │
│ 🔴 Urgent               │  │ 🔴 Urgent               │
└─────────────────────────┘  └─────────────────────────┘
```

### Liste vide

**Utilisateur** : "Supprime toutes mes tâches du jour"

**Claude** :
> J'ai supprimé tes 3 tâches. Tu n'as plus rien aujourd'hui ! 🎉

**Zone 3** :
```
     ✨
Aucune tâche dans le contexte

Posez une question sur vos tâches
ou créez-en une nouvelle
```

## Prompt système

Le prompt système de Claude contient ces instructions :

```
**FORMAT DES RÉPONSES** : 
- Utilise le Markdown pour structurer tes réponses
- **RÉFÉRENCE AUX TÂCHES** : Quand tu parles d'une tâche, 
  TOUJOURS inclure son ID au format [TASK:id]
  
Exemple : "J'ai créé **Appeler Marie** [TASK:abc-123] pour demain."

**TRÈS IMPORTANT** : N'oublie JAMAIS d'inclure [TASK:id] 
pour chaque tâche mentionnée !
```

## Styling CSS

Le CSS custom gère le rendu Markdown :

```css
/* Markdown dans les messages */
.prose strong { font-weight: 600; }
.prose em { font-style: italic; }
.prose ul, .prose ol { padding-left: 1.5em; }

/* Références de tâches */
.prose code[data-task-id] {
  background-color: #DBEAFE;
  color: #1E40AF;
  border: 1px solid #93C5FD;
  cursor: pointer;
}
```

## Limites et évolutions possibles

### Limites actuelles
- ⚠️ Claude doit **respecter le format** [TASK:id]
- ⚠️ Si Claude oublie le format, la tâche n'apparaît pas
- ⚠️ Pas de synchronisation temps réel (seulement après message)

### Évolutions possibles
- 🔮 Cliquer sur [TASK:id] pour scroller vers la tâche
- 🔮 Highlight de la tâche mentionnée dans la zone 3
- 🔮 Historique des tâches du contexte
- 🔮 Export de la conversation avec tâches
- 🔮 Suggestions automatiques de tâches à afficher

## Debugging

Si les tâches n'apparaissent pas :

1. **Activer le mode debug** 🐛
2. **Vérifier l'onglet Logs** :
   - "🔍 Extraction des tâches du contexte..."
   - "X tâches mentionnées: [...]"
   - "📋 X tâches récupérées"
3. **Vérifier la réponse de Claude** :
   - Contient-elle des [TASK:id] ?
   - Format correct ?
4. **Vérifier l'onglet Tools** :
   - Les tools sont-ils appelés ?
   - Les résultats contiennent-ils des task_id ?

## Performance

- ⚡ **Parse regex** : ~1ms pour extraire les IDs
- ⚡ **Récupération Weaviate** : ~10-50ms par tâche
- ⚡ **Rendu React** : instantané

Total : **< 100ms** pour afficher le contexte

