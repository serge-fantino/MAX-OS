# 📎 Références Contextuelles

## 🎯 Concept

Le système de **références contextuelles** permet d'ajouter des objets (tâches, événements, projets, personnes, lieux) au contexte de conversation avec Claude. L'assistant peut ensuite utiliser ces références pour comprendre le contexte sans que l'utilisateur ait besoin de répéter les informations.

## 💡 Cas d'Usage

### Exemple 1 : Créer des tâches liées à un événement
```
1. Sélectionner un événement "Réunion Client Dupont" 
   → Il apparaît en badge au-dessus de l'input

2. Demander : "Crée les tâches de préparation"
   → Claude voit l'événement (date, lieu, participants) et crée automatiquement :
      - Préparer l'ordre du jour (due_date = veille de l'événement)
      - Réserver la salle (location = même que l'événement)
      - Envoyer l'invitation aux participants
```

### Exemple 2 : Rechercher des tâches liées à un projet
```
1. Sélectionner le projet "Refonte Site Web"
   → Badge [📁 Refonte Site Web ×]

2. Demander : "Quelles sont les tâches en retard ?"
   → Claude filtre automatiquement par project_id
```

### Exemple 3 : Planifier autour d'un événement
```
1. Sélectionner l'événement "Formation React Next Week"
   → Badge [📅 Formation React Next Week ×]

2. Demander : "Est-ce que j'ai des conflits d'horaire ?"
   → Claude utilise la date et le lieu de l'événement pour vérifier les conflits
```

## 🎨 Interface Utilisateur

### Ajouter une Référence
- **Bouton 📎 sur les cartes** : Apparaît au survol
- **Click sur le bouton** : Ajoute l'objet au contexte
- **Badge coloré** : Apparaît au-dessus de l'input dans le chat

### Badge de Référence
Format : `[🔗 Type: Label ×]`
- **Icône** : Indique le type (📅 Event, ✅ Task, 📁 Project, 👤 Person, 📍 Location)
- **Couleur** : Code couleur par type
- **Label** : Titre/nom de l'objet
- **× (bouton)** : Retire la référence du contexte

### Types et Couleurs
| Type | Icône | Couleur |
|------|-------|---------|
| Event | 📅 | Violet |
| Task | ✅ | Bleu |
| Project | 📁 | Vert |
| Person | 👤 | Orange |
| Location | 📍 | Rose |

## 🔧 Architecture Technique

### Frontend (`ContextReferences.jsx`)
Composant qui affiche les références sous forme de badges cliquables.

```jsx
<ContextReferences 
  references={contextReferences}
  onRemove={handleRemoveReference}
/>
```

### État Global (`App.jsx`)
```javascript
const [contextReferences, setContextReferences] = useState([])

// Structure d'une référence
{
  type: 'event',    // 'task' | 'event' | 'project' | 'person' | 'location'
  id: 'uuid-123',   // ID Weaviate de l'objet
  label: 'Réunion Client',  // Label affiché
  data: {...}       // Données optionnelles (chargées côté backend)
}
```

### Backend (`api_server.py`)

**1. Modèle de requête**
```python
class ReferenceItem(BaseModel):
    type: str
    id: str
    label: str
    data: Optional[dict] = None

class ChatRequest(BaseModel):
    message: str
    context: Optional[str] = ""
    references: Optional[List[ReferenceItem]] = []
```

**2. Chargement des détails**
```python
def load_reference_details(ref: ReferenceItem) -> dict:
    """Charge les détails complets d'une référence depuis Weaviate"""
    if ref.type == 'task':
        return weaviate_client.get_task_by_id(ref.id)
    elif ref.type == 'event':
        return weaviate_client.get_event_by_id(ref.id)
    # ... etc
```

**3. Enrichissement du message**
Le backend charge les données complètes de chaque référence et les passe à Claude.

### Claude (`claude_client.py`)

**1. Signature de `send_message`**
```python
def send_message(self, user_message: str, context_references: List[Dict[str, Any]] = None) -> str
```

**2. Enrichissement du message**
Les références sont ajoutées au message utilisateur sous ce format :

```
[Message original de l'utilisateur]

📎 **RÉFÉRENCES CONTEXTUELLES** (objets déjà sélectionnés par l'utilisateur) :

🔗 **EVENT: Réunion Client Dupont**
```json
{
  "id": "abc-123",
  "title": "Réunion Client Dupont",
  "start_date": "2025-10-10T14:00:00Z",
  "end_date": "2025-10-10T16:00:00Z",
  "location": "Bureau Paris",
  "person_ids": ["person-1", "person-2"],
  "project_id": "project-xyz"
}
```
```

**3. System Prompt enrichi**
Le system prompt de Claude contient maintenant une section expliquant :
- Comment interpréter les références contextuelles
- Comment utiliser les IDs pour créer/filtrer des objets liés
- Que l'utilisateur peut dire "ce projet", "cet événement" pour faire référence aux objets contextuels
- Qu'il n'a pas besoin de demander des précisions si l'info est dans les références

## 🔄 Flux Complet

```
1. Frontend: User clique sur 📎 d'un événement
   → setContextReferences([...prev, {type: 'event', id: '...', label: '...'}])

2. Frontend: User tape "crée les tâches de préparation"
   → POST /api/chat {message: "...", references: [{...}]}

3. Backend (api_server.py): 
   - Charge les détails complets de chaque référence depuis Weaviate
   - Enrichit les références avec les données complètes

4. Backend (claude_client.py):
   - Ajoute les références au message utilisateur (format JSON)
   - Envoie à Claude API

5. Claude:
   - Lit le message + les références contextuelles
   - Comprend que "les tâches de préparation" = pour cet événement
   - Utilise event_id, location, start_date pour créer des tâches pertinentes

6. Backend → Frontend:
   - Retourne la réponse de Claude
   - Affiche les nouvelles tâches créées
```

## ✨ Avantages

### Pour l'Utilisateur
- **Moins de répétition** : Pas besoin de re-spécifier le contexte à chaque question
- **Plus naturel** : Parler de "ce projet", "cet événement" comme dans une vraie conversation
- **Visual feedback** : Les badges montrent clairement le contexte actif

### Pour Claude
- **Contexte complet** : Toutes les données de l'objet (date, lieu, participants, etc.)
- **Pas d'ambiguïté** : Les IDs permettent de référencer précisément les objets
- **Moins d'aller-retours** : Pas besoin de demander des clarifications

### Pour le Système
- **Économie de tokens** : Les références sont ajoutées seulement quand nécessaire
- **Traçabilité** : Les logs debug montrent quelles références ont été utilisées
- **Réutilisable** : Le système fonctionne pour tous les types d'objets (extensible)

## 🚀 Utilisation

### Mode d'emploi
1. **Ajouter une référence** : Survoler un objet (tâche, événement, etc.) et cliquer sur 📎
2. **Vérifier le contexte** : Les badges apparaissent au-dessus de l'input
3. **Poser une question** : "crée des tâches liées", "montre-moi les conflits", etc.
4. **Retirer une référence** : Cliquer sur × dans le badge

### Bonnes Pratiques
- **1-3 références max** : Éviter de surcharger le contexte
- **Pertinence** : N'ajouter que les références utiles pour la question
- **Nettoyage** : Retirer les références quand on change de sujet

### Exemples de Questions

Avec un **événement** en référence :
- "Crée les tâches de préparation"
- "Qui sont les participants ?"
- "Est-ce que j'ai des conflits d'horaire ?"
- "Rappelle-moi 1 jour avant"

Avec un **projet** en référence :
- "Quelles sont les tâches restantes ?"
- "Crée une réunion de suivi"
- "Liste les personnes impliquées"
- "Quel est l'avancement ?"

Avec une **personne** en référence :
- "Quelles sont ses tâches ?"
- "Planifie un 1-on-1"
- "À quels projets participe-t-elle ?"

## 🔮 Évolutions Possibles

### À court terme
- Ajouter un compteur de références actives dans le header
- Permettre d'ajouter plusieurs objets d'un coup (sélection multiple)
- Historique des références récemment utilisées

### À moyen terme
- Auto-suggestion de références pertinentes
- Références temporaires (supprimées après la réponse)
- Groupes de références (ex: "Projet X avec toutes ses tâches")

### À long terme
- Graphe de relations entre objets
- Références implicites (détection automatique dans le message)
- Suggestions contextuelles basées sur l'historique

