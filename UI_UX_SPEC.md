# Spécifications UX - Interface Graphique de l'Assistant

## 🎯 Vue d'ensemble

Interface web en **3 zones principales** pour gérer l'assistant conversationnel avec une visualisation temps réel des données.

## 📐 Layout Global

```
┌─────────────────────────────────────────────────────────────────┐
│  🤖 Assistant Personnel - Powered by Claude + Weaviate         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌────────────────┐  ┌──────────────────┐  ┌────────────────┐ │
│  │                │  │                  │  │                │ │
│  │   ZONE 1       │  │     ZONE 2       │  │    ZONE 3      │ │
│  │   Contexte     │  │   Conversation   │  │    Tâches      │ │
│  │   Utilisateur  │  │                  │  │   (Post-its)   │ │
│  │                │  │                  │  │                │ │
│  │   (~20% width) │  │   (~40% width)   │  │  (~40% width)  │ │
│  │                │  │                  │  │                │ │
│  └────────────────┘  └──────────────────┘  └────────────────┘ │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎨 ZONE 1 : Contexte & Instructions Utilisateur

### Objectif
Permettre à l'utilisateur de définir son contexte personnel pour que l'assistant adapte ses réponses.

### Layout
```
┌────────────────────────────┐
│ 👤 Contexte Utilisateur    │
├────────────────────────────┤
│                            │
│ 📝 Instructions système    │
│ ┌────────────────────────┐ │
│ │ Exemple:               │ │
│ │ - Mon bureau est à     │ │
│ │   Paris 15ème          │ │
│ │ - Je travaille pour    │ │
│ │   Acme Corp            │ │
│ │ - Ma semaine type:     │ │
│ │   Lun-Ven 9h-18h       │ │
│ └────────────────────────┘ │
│                            │
│ [💾 Sauvegarder]          │
│                            │
├────────────────────────────┤
│ ⚙️ Paramètres              │
├────────────────────────────┤
│ 🏠 Lieux favoris           │
│   • Bureau                 │
│   • Domicile              │
│   + Ajouter               │
│                            │
│ 👥 Contacts fréquents      │
│   • Marie (collègue)      │
│   • Client Acme           │
│   + Ajouter               │
│                            │
│ 📊 Projets actifs          │
│   • Déménagement          │
│   • Projet X              │
│   + Ajouter               │
│                            │
└────────────────────────────┘
```

### Fonctionnalités

#### 1.1 Instructions Système (Textarea éditable)
- **Contenu** : Texte libre pour donner du contexte à l'assistant
- **Exemples** :
  - "Mon bureau est à Paris 15ème"
  - "Je préfère travailler le matin"
  - "Je ne travaille jamais le vendredi après-midi"
  - "Mes réunions durent généralement 1h"
- **Persistance** : Sauvegardé dans Weaviate ou localStorage
- **Utilisation** : Ajouté au contexte système de Claude à chaque message

#### 1.2 Raccourcis vers Entités
- **Lieux favoris** : Liste cliquable des lieux fréquents
  - Clic → Affiche les détails
  - Badge avec nombre de tâches liées
  
- **Contacts fréquents** : Top 5-10 personnes les plus mentionnées
  - Clic → Affiche les tâches liées à cette personne
  
- **Projets actifs** : Projets en cours
  - Clic → Filtre les tâches du projet

#### 1.3 Boutons d'action rapide
```
[+ Nouvelle tâche] [🔍 Rechercher] [📊 Statistiques]
```

### Design
- **Couleur** : Fond gris clair (#F5F5F5)
- **Police** : Roboto ou Inter
- **Icônes** : Material Icons ou Lucide
- **Style** : Card avec shadow légère, coins arrondis

---

## 💬 ZONE 2 : Conversation

### Objectif
Interface de dialogue classique avec indication claire de ce qui est mémorisé.

### Layout
```
┌─────────────────────────────────────┐
│ 💬 Conversation                     │
├─────────────────────────────────────┤
│                                     │
│ ┌─────────────────────────────────┐ │
│ │ 🕐 Il y a 2 minutes             │ │
│ │ Vous: Ajoute une tâche...       │ │
│ │                                 │ │
│ │ 🤖 Assistant:                   │ │
│ │ J'ai créé la tâche...           │ │
│ │                                 │ │
│ │ 🔧 Tools utilisés:              │ │
│ │   • get_current_datetime ✓     │ │
│ │   • create_task ✓              │ │
│ │                                 │ │
│ │ 💾 Enregistré en mémoire       │ │
│ └─────────────────────────────────┘ │
│                                     │
│ ┌─────────────────────────────────┐ │
│ │ 🕐 Il y a 5 minutes             │ │
│ │ Vous: Quel jour sommes-nous ?   │ │
│ │                                 │ │
│ │ 🤖 Assistant:                   │ │
│ │ Nous sommes samedi 4 octobre... │ │
│ │                                 │ │
│ │ 🔧 Tool: get_current_datetime ✓ │ │
│ └─────────────────────────────────┘ │
│                                     │
│ [Scroll automatique vers le bas]   │
│                                     │
├─────────────────────────────────────┤
│ 📝 Votre message...                 │
│ ┌─────────────────────────────────┐ │
│ │                                 │ │
│ │ [Zone de saisie]                │ │
│ │                                 │ │
│ └─────────────────────────────────┘ │
│                                     │
│ [📎] [🎤] [Envoyer ➤]              │
│                                     │
│ ℹ️ Cet échange sera mémorisé       │
└─────────────────────────────────────┘
```

### Fonctionnalités

#### 2.1 Messages Utilisateur
- **Style** : Bulle alignée à droite, fond bleu (#2563EB)
- **Contenu** : Texte du message
- **Timestamp** : Heure relative ("Il y a 2 minutes")

#### 2.2 Messages Assistant
- **Style** : Bulle alignée à gauche, fond gris clair (#E5E7EB)
- **Contenu** : Réponse de l'assistant (Markdown supporté)
- **Tools utilisés** : Badge discret montrant quels tools ont été appelés
  - ✓ = succès (vert)
  - ✗ = erreur (rouge)
  - Clic sur badge → Affiche les détails (paramètres + résultat)

#### 2.3 Indicateurs de Mémoire
- **Badge "💾 Enregistré"** : Indique que cet échange est sauvegardé dans Weaviate
- **Badge "🧠 Mémoire locale"** : Seulement dans l'historique de session
- **Tooltip** : Explique la différence entre mémoire courte/longue terme

#### 2.4 Zone de Saisie
- **Textarea** : Auto-resize, max 5 lignes puis scroll
- **Placeholder** : "Posez une question, créez une tâche, recherchez..."
- **Boutons** :
  - 📎 Attacher (futur : fichiers, images)
  - 🎤 Vocal (futur : speech-to-text)
  - ➤ Envoyer (ou Entrée)

#### 2.5 États
- **Typing indicator** : "🤖 L'assistant réfléchit..." (avec animation de points)
- **Tool execution** : "🔧 Exécution de create_task..." (en temps réel)
- **Erreur** : Message d'erreur rouge avec possibilité de réessayer

### Design
- **Couleur** : Fond blanc
- **Messages** : Bulles avec shadow, max-width 80%
- **Animation** : Apparition en fade-in
- **Scroll** : Auto-scroll vers le bas sur nouveau message

---

## 📋 ZONE 3 : Visualisation des Tâches (Post-its)

### Objectif
Afficher les tâches sous forme de post-its interactifs, mis à jour en temps réel selon le contexte de la conversation.

### Layout
```
┌───────────────────────────────────────┐
│ 📋 Tâches                             │
│                                       │
│ 🔍 [Rechercher...]  [Filtres ▼]      │
│                                       │
│ Vue: [📋 Liste] [📅 Calendrier] [📊] │
├───────────────────────────────────────┤
│                                       │
│ ┌─────────┐  ┌─────────┐  ┌─────────┐│
│ │🔴 Urgent│  │🟡 Normal│  │🟢 Fait  ││
│ │─────────│  │─────────│  │─────────││
│ │Appeler  │  │Courses  │  │✓ Email  ││
│ │Marie    │  │         │  │envoyé   ││
│ │         │  │📍Bureau │  │         ││
│ │📅 14h   │  │📅 Demain│  │✓ Hier   ││
│ │👤 Marie │  │         │  │         ││
│ └─────────┘  └─────────┘  └─────────┘│
│                                       │
│ ┌─────────┐  ┌─────────┐             │
│ │🟡 Normal│  │🟡 Normal│             │
│ │─────────│  │─────────│             │
│ │Réunion  │  │Rapport  │             │
│ │projet X │  │mensuel  │             │
│ │         │  │         │             │
│ │📅 Lun   │  │📅 Ven   │             │
│ │📁 ProjetX│  │📁 Admin│             │
│ └─────────┘  └─────────┘             │
│                                       │
│ [+ Nouvelle tâche]                    │
│                                       │
└───────────────────────────────────────┘
```

### Fonctionnalités

#### 3.1 Affichage Contextuel
Les tâches affichées changent selon le contexte de la conversation :

**Exemple 1** : L'utilisateur demande "Qu'est-ce que j'ai aujourd'hui ?"
→ Affiche uniquement les tâches du jour

**Exemple 2** : L'utilisateur crée une tâche
→ Affiche la nouvelle tâche avec une animation (apparition + highlight)

**Exemple 3** : L'utilisateur cherche "Marie"
→ Affiche toutes les tâches liées à Marie

**Exemple 4** : Vue par défaut
→ Affiche les tâches à venir (7 prochains jours)

#### 3.2 Post-it Interactif
Chaque post-it contient :

**Header** :
- 🔴🟡🟢 Pastille de priorité
- Titre de la tâche (éditable inline)
- [×] Bouton fermer/supprimer

**Body** :
- 📅 Date/heure (format relatif : "Demain à 14h")
- 📍 Lieu (si défini)
- 👤 Personne(s) liée(s) (badge cliquable)
- 📁 Projet (badge cliquable)
- 🏷️ Tags (badges)
- Description (tronquée, "... voir plus")

**Footer** :
- ☐ Checkbox "Terminé"
- 🔧 Bouton "Éditer"
- 💬 Nombre de conversations liées

**Interactions** :
- **Clic sur post-it** : Ouvre modal avec détails complets
- **Drag & drop** : Réorganiser (futur : change priorité/statut)
- **Double-clic sur titre** : Édition inline
- **Checkbox** : Marque comme terminé (animation de rayure + déplacement vers "Fait")
- **Hover** : Montre ombre + boutons d'action

#### 3.3 Couleurs des Post-its

**Par priorité** :
- 🔴 Urgent : Rouge (#EF4444)
- 🟠 Haute : Orange (#F97316)
- 🟡 Normale : Jaune (#FACC15)
- 🟢 Basse : Vert clair (#84CC16)
- ⚪ Terminée : Gris (#9CA3AF) + rayure

**Alternative : Par projet** (couleur définie)

#### 3.4 Filtres et Vues

**Barre de filtres** :
```
[Statut ▼] [Priorité ▼] [Date ▼] [Lieu ▼] [Personne ▼] [Projet ▼]
```

**Vues disponibles** :
1. **📋 Liste** : Post-its en grille (défaut)
2. **📅 Calendrier** : Vue semaine avec tâches positionnées
3. **📊 Kanban** : Colonnes To Do / In Progress / Done
4. **🗺️ Carte** : Tâches groupées par lieu (si coordonnées GPS)

#### 3.5 Actions en Masse
Sélection multiple → Actions :
- ✓ Marquer comme terminé
- 🗑️ Supprimer
- 📁 Déplacer vers projet
- 🏷️ Ajouter tag
- 📅 Changer date

#### 3.6 Connexion Temps Réel
- **WebSocket ou polling** : Mise à jour auto quand l'assistant crée/modifie une tâche
- **Animation** : Nouvelle tâche apparaît avec effet fade-in + bounce
- **Badge "Nouveau"** : Pendant 5 secondes sur les tâches récentes

### Modal de Détail
Clic sur post-it → Modal s'ouvre :

```
┌──────────────────────────────────────────────┐
│ ✏️ Détails de la tâche              [×]     │
├──────────────────────────────────────────────┤
│                                              │
│ Titre: ┌────────────────────────────────┐   │
│        │ Appeler Marie                  │   │
│        └────────────────────────────────┘   │
│                                              │
│ Description:                                 │
│ ┌──────────────────────────────────────┐    │
│ │ Discuter du projet X et confirmer   │    │
│ │ la réunion de lundi prochain        │    │
│ └──────────────────────────────────────┘    │
│                                              │
│ 📅 Date: [14/10/2025] ⏰ [14:00]           │
│ 🔴 Priorité: [Urgent ▼]                    │
│ ☐ Statut: [À faire ▼]                      │
│                                              │
│ 📍 Lieu: [Bureau ▼] (+ Créer nouveau)      │
│ 👤 Personne: [Marie ▼] (+ Créer nouveau)   │
│ 📁 Projet: [Projet X ▼]                    │
│                                              │
│ 🏷️ Tags: [travail] [urgent] [+ Ajouter]   │
│                                              │
│ 🔄 Récurrent: [ ] Oui                       │
│                                              │
│ ──────────────────────────────────────       │
│ 📊 Métadonnées                               │
│   Créée le: 04/10/2025 à 13:45             │
│   Modifiée le: 04/10/2025 à 14:12          │
│   ID: abc123...                             │
│                                              │
│ 💬 Conversations liées (2)                  │
│   • "Ajoute une tâche..." (il y a 1h)      │
│   • "Rappelle-moi..." (il y a 2 jours)     │
│                                              │
│ [🗑️ Supprimer] [📋 Dupliquer] [💾 Enregistrer] │
│                                              │
└──────────────────────────────────────────────┘
```

---

## 🔧 Source des Données (Zone 3)

### Option A : Via Tools (Debug/Transparent)
**Avantage** : Tu vois exactement ce qui se passe
- Les tools return leurs résultats
- Frontend intercepte les résultats des tools
- Affiche ce qui a été créé/modifié/recherché

**Exemple** :
```javascript
// Tool result intercepté
{
  "tool": "create_task",
  "result": {
    "success": true,
    "task": { id: "123", title: "Appeler Marie", ... }
  }
}
→ Frontend ajoute ce post-it avec animation
```

### Option B : Via Output LLM (Naturel)
**Avantage** : Plus naturel, l'assistant décide ce qui est important
- Claude mentionne dans sa réponse ce qu'il a fait
- Frontend parse le markdown ou utilise des markers
- Affiche selon les instructions de Claude

**Exemple** :
```markdown
Assistant: "J'ai créé 3 tâches pour toi :
- Appeler Marie demain
- Faire les courses
- Réunion lundi

[DISPLAY_TASKS: ids=123,456,789]"
```

### **Recommandation : Hybride (A + B)**

1. **Par défaut** : Utilise les résultats des tools (Option A)
   - C'est fiable et précis
   - Tu sais exactement ce qui a été créé/modifié
   
2. **Complément** : Parse aussi l'output de Claude (Option B)
   - Pour les nuances et explications
   - Pour les suggestions ("Tu as aussi ces tâches...")

3. **Vue par défaut** : Requête automatique au load
   ```javascript
   // Au chargement de la page
   fetchTasks({ 
     status: "todo",
     date_filter: "next_7_days",
     limit: 20 
   })
   ```

---

## 🎨 Design System

### Couleurs
```
Primary:    #2563EB (Blue)
Secondary:  #7C3AED (Purple)
Success:    #10B981 (Green)
Warning:    #F59E0B (Orange)
Error:      #EF4444 (Red)
Gray:       #6B7280
Background: #F9FAFB
```

### Typography
```
Heading:    Inter/Roboto Bold, 24px
Body:       Inter/Roboto Regular, 14px
Caption:    Inter/Roboto Regular, 12px
```

### Spacing
```
xs:  4px
sm:  8px
md:  16px
lg:  24px
xl:  32px
```

### Animations
```
Fade in:    300ms ease
Slide:      200ms ease-out
Bounce:     400ms cubic-bezier
```

---

## 📱 Responsive

### Desktop (> 1200px)
- Layout 3 colonnes comme décrit ci-dessus

### Tablet (768px - 1200px)
- Zone 1 (contexte) devient un drawer coulissant
- Zones 2 et 3 côte à côte (50/50)

### Mobile (< 768px)
- Onglets pour switcher entre Conversation et Tâches
- Zone 1 accessible via menu hamburger

---

## 🚀 Stack Technique Suggéré

### Frontend
- **Framework** : React ou Vue.js
- **UI Library** : Tailwind CSS + Shadcn/ui (ou Chakra UI)
- **Icons** : Lucide React
- **State** : Zustand ou Jotai
- **Markdown** : react-markdown
- **Animations** : Framer Motion

### Backend API
- **FastAPI** (Python) ou Express (Node)
- **WebSockets** : Pour updates temps réel
- **Auth** (futur) : JWT

### Communication
```
Frontend <--HTTP/WS--> API <---> Weaviate
                        └----> Claude API
```

---

## 🎯 Priorités d'Implémentation

### Phase 1 (MVP) - Semaine 1-2
1. ✅ Layout 3 zones basique
2. ✅ Zone 2 : Conversation fonctionnelle
3. ✅ Zone 3 : Affichage des tâches en post-its (vue simple)
4. ✅ Création de tâche via conversation
5. ✅ Modal de détail

### Phase 2 - Semaine 3
1. Zone 1 : Contexte utilisateur
2. Zone 3 : Filtres et recherche
3. Édition inline des tâches
4. Affichage des tools utilisés

### Phase 3 - Semaine 4
1. Vues alternatives (calendrier, kanban)
2. Actions en masse
3. Animations et transitions
4. WebSocket pour temps réel

### Phase 4 - Futur
1. Drag & drop
2. Détection de conflits visuelle
3. Mode sombre
4. Export/Import
5. Statistiques et analytics

---

## 💡 Interactions Clés

### Scénario 1 : Créer une tâche
```
1. User tape: "Ajoute une tâche: appeler Marie demain à 14h"
2. Zone 2: Message apparaît
3. Zone 2: "🔧 create_task..." pendant exécution
4. Zone 2: Réponse de Claude
5. Zone 3: Nouveau post-it apparaît avec animation
6. Zone 3: Badge "Nouveau" pendant 5s
```

### Scénario 2 : Rechercher des tâches
```
1. User tape: "Qu'est-ce que j'ai aujourd'hui ?"
2. Zone 2: Message + réponse
3. Zone 3: Filtre automatiquement vers tâches du jour
4. Zone 3: Header montre "Tâches d'aujourd'hui (3)"
```

### Scénario 3 : Modifier une tâche via UI
```
1. User clique sur post-it
2. Modal s'ouvre avec détails
3. User modifie le titre
4. User clique "Enregistrer"
5. Zone 2: Message système "✓ Tâche mise à jour"
6. Zone 3: Post-it se met à jour avec animation
```

---

## ❓ Questions Ouvertes

1. **Authentification** : Multi-utilisateurs ou mono-utilisateur ?
2. **Stockage contexte utilisateur** : Weaviate ou localStorage ?
3. **Temps réel** : WebSocket ou polling ?
4. **Framework** : React, Vue, ou Svelte ?
5. **Hébergement** : Local, Vercel, ou autre ?

---

Cette spec est un point de départ. On peut l'ajuster selon tes préférences ! 🎨

Qu'en penses-tu ? Des ajustements à faire ?

