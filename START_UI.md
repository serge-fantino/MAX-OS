# 🚀 Démarrage de l'Interface Web

## Prérequis

1. **Python** : Backend configuré et fonctionnel
2. **Node.js** : Version 18+ (https://nodejs.org/)

## Installation

### 1. Backend API

```bash
# Activer l'environnement virtuel
source venv/bin/activate

# Installer les nouvelles dépendances
pip install -r requirements.txt

# Vérifier que tout est OK
python api_server.py
# Devrait afficher "✅ API prête !"
# Accessible sur http://localhost:8000
```

### 2. Frontend

```bash
# Aller dans le dossier frontend
cd frontend

# Installer les dépendances (première fois)
npm install

# Lancer le serveur de développement
npm run dev
# Accessible sur http://localhost:3000
```

## Utilisation

1. **Terminal 1** : Backend API
   ```bash
   source venv/bin/activate
   python api_server.py
   ```

2. **Terminal 2** : Frontend
   ```bash
   cd frontend
   npm run dev
   ```

3. **Navigateur** : Ouvrir http://localhost:3000

## Architecture

```
┌─────────────────────────────────────────┐
│  Frontend (React)                       │
│  http://localhost:3000                  │
└──────────────┬──────────────────────────┘
               │ HTTP/API
               ▼
┌─────────────────────────────────────────┐
│  Backend API (FastAPI)                  │
│  http://localhost:8000                  │
└──────────────┬──────────────────────────┘
               │
               ├─► Claude API
               │
               └─► Weaviate Cloud
```

## Zones de l'Interface

### Zone 1 (Gauche) - Contexte
- Instructions système (persiste en localStorage)
- Lieux favoris
- Contacts fréquents
- Projets actifs

### Zone 2 (Centre) - Conversation
- Messages utilisateur/assistant
- Indicateurs de tools utilisés
- Zone de saisie

### Zone 3 (Droite) - Tâches
- Post-its colorés par priorité
- Recherche et filtres
- Édition rapide (checkbox, suppression)

## Fonctionnalités Actuelles

✅ Conversation avec l'assistant
✅ Affichage des tâches en post-its
✅ Filtres contextuels (lieux, personnes, projets)
✅ Création/modification/suppression de tâches
✅ Instructions utilisateur personnalisées

## Prochaines Étapes

- [ ] Modal de détail de tâche
- [ ] Vues alternatives (calendrier, kanban)
- [ ] WebSocket pour temps réel
- [ ] Drag & drop
- [ ] Mode sombre

## Troubleshooting

### Port 3000 déjà utilisé
```bash
# Changer le port dans vite.config.js
server: { port: 3001 }
```

### Port 8000 déjà utilisé
```bash
# Changer le port dans api_server.py
uvicorn.run(app, port=8001)
# Et mettre à jour vite.config.js proxy
```

### Erreur CORS
Vérifier que le backend autorise `http://localhost:3000` dans `CORSMiddleware`

### API ne répond pas
1. Vérifier que le backend est lancé
2. Vérifier `.env` avec les clés API
3. Consulter les logs dans le terminal backend

