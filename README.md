# MAX-OS : Assistant Conversationnel avec Mémoire

Un assistant personnel intelligent capable de gérer une todo list via dialogue naturel, utilisant Claude Sonnet et Weaviate.

## 🚀 Installation

### **Méthode Simple (Recommandée)**
```bash
# Configuration et démarrage automatique
./start.sh
```

### **Méthode Manuelle**

#### 1. Prérequis
- Python 3.11 ou supérieur
- Node.js 18 ou supérieur
- Un compte Anthropic (pour Claude) : https://console.anthropic.com/
- Un cluster Weaviate Cloud : https://console.weaviate.cloud/ (gratuit)

#### 2. Configuration initiale
```bash
# Configuration automatique
./setup.sh
```

#### 3. Configuration manuelle (alternative)
```bash
# Créer un environnement virtuel
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend
cd frontend
npm install
cd ..

# MCP Server
cd mcp_server
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ..
```

## 🎮 Gestion des Services

### **Scripts de Gestion**
```bash
./run_all.sh start     # Démarrer tous les services
./run_all.sh stop      # Arrêter tous les services
./run_all.sh restart   # Redémarrer tous les services
./run_all.sh status    # Voir le statut des services
./run_all.sh logs      # Voir les logs
./run_all.sh help      # Aide complète
```

### **Scripts Rapides**
```bash
./start.sh             # Démarrage rapide (configuration + démarrage)
./stop.sh              # Arrêt rapide
```

### **URLs d'Accès**
- **Interface** : http://localhost:3000
- **API Backend** : http://localhost:8000
- **Documentation API** : http://localhost:8000/docs

### 3. Configuration

#### 3.1 Créer un cluster Weaviate Cloud

1. Aller sur https://console.weaviate.cloud/
2. Créer un compte gratuit
3. Créer un nouveau cluster (Sandbox gratuit)
4. Noter l'URL du cluster (ex: `https://xxxxx.weaviate.network`)
5. Générer une clé API dans les paramètres

#### 3.2 Obtenir une clé API Anthropic

1. Aller sur https://console.anthropic.com/
2. Créer un compte
3. Aller dans "API Keys"
4. Créer une nouvelle clé
5. Noter la clé (commence par `sk-ant-api03-...`)

#### 3.3 Configurer les variables d'environnement

```bash
# Copier le fichier d'exemple
cp .env.example .env

# Éditer le fichier .env et remplir vos clés
nano .env  # ou avec votre éditeur préféré
```

Remplir dans `.env` :
```
ANTHROPIC_API_KEY=sk-ant-api03-votre-cle-ici
WEAVIATE_URL=https://votre-cluster.weaviate.network
WEAVIATE_API_KEY=votre-cle-weaviate-ici
```

## 📦 Structure du Projet

```
weaviate/
├── README.md                          # Ce fichier
├── requirements.txt                   # Dépendances Python
├── .env.example                       # Template de configuration
├── .env                              # Votre configuration (à créer)
├── SPECIFICATIONS_FONCTIONNELLES.md  # Specs détaillées
├── ARCHITECTURE_TECHNIQUE.md         # Architecture détaillée
│
├── backend/                          # Code principal
│   ├── main.py                       # Point d'entrée (à créer)
│   ├── config.py                     # Configuration
│   │
│   ├── assistant/                    # Module assistant
│   │   ├── __init__.py
│   │   ├── claude_client.py          # Client Claude (à créer)
│   │   └── conversation.py           # Gestion conversation (à créer)
│   │
│   ├── tools/                        # Module tools
│   │   ├── __init__.py
│   │   ├── task_tools.py             # Tools pour tâches (à créer)
│   │   └── context_tools.py          # Tools pour contexte (à créer)
│   │
│   ├── database/                     # Module database
│   │   ├── __init__.py
│   │   ├── weaviate_client.py        # Client Weaviate (à créer)
│   │   └── schemas.py                # Schémas collections (à créer)
│   │
│   └── utils/                        # Module utils
│       ├── __init__.py
│       ├── date_parser.py            # Parsing dates FR (à créer)
│       └── validators.py             # Validations (à créer)
```

## 🎯 Statut du Projet

✅ **Version 1.0 - Complète et fonctionnelle**

Tous les composants principaux sont implémentés :
- ✅ Schémas Weaviate (Tasks et Conversations)
- ✅ Client Weaviate avec toutes les opérations CRUD
- ✅ Parsing de dates en français
- ✅ 4 tools principaux (create, search, update, delete)
- ✅ Client Claude avec function calling
- ✅ Gestion de conversation et mémoire
- ✅ Interface CLI complète

## 📚 Documentation

- [Spécifications Fonctionnelles](./SPECIFICATIONS_FONCTIONNELLES.md)
- [Architecture Technique](./ARCHITECTURE_TECHNIQUE.md)
- [Guide de Migration](./MIGRATION_GUIDE.md) - Comment modifier les schémas sans perdre de données

## 🔧 Utilisation

```bash
# Activer l'environnement
source venv/bin/activate

# Lancer l'assistant (méthode recommandée)
./run.sh

# ou directement
python -m backend.main
```

Pour un guide détaillé, consultez [QUICKSTART.md](./QUICKSTART.md)

## 📝 Notes

- Le cluster Weaviate Cloud gratuit est suffisant pour commencer
- Les embeddings peuvent utiliser les modèles intégrés de Weaviate (pas besoin d'OpenAI)
- Claude Sonnet 4.5 gère nativement le français

## 🆘 Aide

En cas de problème :
1. Vérifier que le fichier `.env` est bien configuré
2. Vérifier que l'environnement virtuel est activé
3. Vérifier que toutes les dépendances sont installées
4. Consulter les logs pour plus de détails

