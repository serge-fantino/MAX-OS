# Frontend - Assistant Personnel

Interface web minimaliste pour l'assistant conversationnel.

## 🚀 Installation

```bash
# Installer les dépendances
npm install

# Lancer en mode développement
npm run dev
```

L'application sera disponible sur http://localhost:3000

## 🏗️ Structure

```
src/
├── components/
│   ├── ContextPanel.jsx   # Zone 1: Contexte utilisateur
│   ├── ChatPanel.jsx      # Zone 2: Conversation
│   ├── TasksPanel.jsx     # Zone 3: Tâches
│   └── TaskCard.jsx       # Carte de tâche (post-it)
├── App.jsx                # Composant principal
├── main.jsx              # Point d'entrée
└── index.css             # Styles globaux
```

## 🎨 Design

- **Framework**: React 18 + Vite
- **Styling**: Tailwind CSS
- **Icons**: Lucide React
- **API**: Axios

## 📡 API

Le frontend communique avec le backend FastAPI sur `http://localhost:8000`

Endpoints:
- `POST /api/chat` - Envoyer un message
- `GET /api/tasks` - Récupérer les tâches
- `PATCH /api/tasks/{id}` - Mettre à jour une tâche
- `DELETE /api/tasks/{id}` - Supprimer une tâche

