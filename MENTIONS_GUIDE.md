# Guide des Mentions Cliquables

## 🎯 Concept

Le système de mentions permet à Claude de créer des **liens cliquables** dans ses réponses pour référencer des objets spécifiques (tâches, événements, projets, personnes, lieux).

## 📝 Format des Mentions

Claude utilise le format : `@[type:id:label]`

### Types supportés :
- **`task`** : Tâches
- **`event`** : Événements  
- **`project`** : Projets
- **`person`** : Personnes/Contacts
- **`location`** : Lieux

### Exemples :
```
@[task:abc-123:Appeler Marie]
@[event:def-456:Réunion équipe]
@[project:ghi-789:Refonte site web]
@[person:jkl-012:Marie Dupont]
@[location:mno-345:Bureau Paris]
```

## 🎨 Rendu Visuel

Les mentions deviennent des **boutons stylisés** avec :
- **Icône** spécifique au type d'objet
- **Couleur** distinctive par type
- **Effet hover** pour l'interactivité
- **Tooltip** informatif

### Couleurs par type :
- 🔵 **Tâches** : Bleu
- 🟣 **Événements** : Violet  
- 🟢 **Projets** : Vert
- 🟠 **Personnes** : Orange
- 🔵 **Lieux** : Bleu

## ⚡ Interaction

**Clic sur une mention** → Ouvre le détail de l'objet dans le panneau latéral

## 🔧 Implémentation Technique

### Frontend :
- **`MarkdownWithMentions.jsx`** : Composant qui transforme les mentions en boutons
- **Regex** : Détection du pattern `@[type:id:label]`
- **Intégration** : Dans `ChatPanel.jsx` pour les réponses de Claude

### Backend :
- **Prompt système** : Instructions pour Claude sur l'utilisation des mentions
- **Exemples** : Format et cas d'usage dans le prompt

## 📋 Instructions pour Claude

Claude a été configuré pour :
1. **Utiliser les mentions** quand il référence des objets spécifiques
2. **Inclure l'ID réel** de l'objet (pas d'exemple)
3. **Utiliser un label descriptif** pour l'utilisateur
4. **Respecter le format** exact `@[type:id:label]`

## 🎯 Cas d'Usage

### Exemples de réponses avec mentions :
```
✅ "J'ai créé la tâche @[task:abc-123:Appeler Marie] pour demain"
✅ "La @[event:def-456:Réunion équipe] est prévue lundi"  
✅ "Ce projet @[project:ghi-789:Refonte site] avance bien"
✅ "Contacte @[person:jkl-012:Marie Dupont] pour plus d'infos"
✅ "Rendez-vous au @[location:mno-345:Bureau Paris] à 14h"
```

### Avantages :
- **Navigation rapide** vers les détails
- **Contexte visuel** immédiat
- **UX fluide** sans quitter la conversation
- **Références précises** aux objets

## 🚀 Utilisation

1. **Claude mentionne** un objet dans sa réponse
2. **L'utilisateur voit** un bouton stylisé
3. **Clic sur le bouton** → Ouvre le détail
4. **Navigation fluide** dans l'interface

---

*Cette fonctionnalité améliore considérablement l'expérience utilisateur en rendant les références d'objets interactives et navigables !* 🎉
