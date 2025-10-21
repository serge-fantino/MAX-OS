# 🐳 Configuration Weaviate Docker Complète

## 📋 Vue d'ensemble

Cette configuration Docker inclut :
- ✅ **Weaviate** : Base de données vectorielle
- ✅ **Weaviate Studio** : Interface graphique web
- ✅ **Volume persistant** : Données sauvegardées
- ✅ **Logs centralisés** : Monitoring facilité
- ✅ **Health checks** : Surveillance automatique

## 🚀 Démarrage Rapide

### 1. Démarrer Weaviate avec Studio
```bash
./weaviate-docker.sh start
```

### 2. Accéder aux interfaces
- **Weaviate API** : http://localhost:8080
- **Weaviate Studio** : http://localhost:3001
- **API Documentation** : http://localhost:8080/v1/schema

### 3. Ouvrir Studio directement
```bash
./weaviate-docker.sh studio
```

## 🛠️ Commandes Disponibles

```bash
# Démarrer tous les services
./weaviate-docker.sh start

# Arrêter tous les services
./weaviate-docker.sh stop

# Redémarrer
./weaviate-docker.sh restart

# Voir le statut
./weaviate-docker.sh status

# Voir les logs
./weaviate-docker.sh logs
./weaviate-docker.sh logs weaviate
./weaviate-docker.sh logs weaviate-studio

# Ouvrir Studio
./weaviate-docker.sh studio

# Nettoyer les données (DANGEREUX)
./weaviate-docker.sh clean
```

## 📁 Structure des Fichiers

```
weaviate/
├── docker-compose.yml          # Configuration Docker
├── weaviate-docker.sh          # Script de gestion
├── docker.env                  # Variables d'environnement
├── weaviate_data/              # Volume persistant (créé automatiquement)
└── weaviate_logs/              # Logs centralisés (créé automatiquement)
```

## 🔧 Configuration Avancée

### Variables d'Environnement
Le fichier `docker.env` contient :
- `WEAVIATE_URL` : URL de connexion
- `WEAVIATE_API_KEY` : Clé API (vide pour local)
- `ANTHROPIC_API_KEY` : Clé Claude
- `COMPOSE_PROJECT_NAME` : Nom du projet Docker

### Ports Utilisés
- **8080** : Weaviate API REST
- **50051** : Weaviate gRPC
- **3001** : Weaviate Studio

### Volumes
- `weaviate_data` : Données persistantes
- `weaviate_logs` : Logs des services

## 🐛 Dépannage

### Weaviate ne démarre pas
```bash
# Vérifier les logs
./weaviate-docker.sh logs weaviate

# Vérifier Docker
docker ps
docker-compose ps
```

### Studio inaccessible
```bash
# Vérifier que Weaviate est prêt
curl http://localhost:8080/v1/meta

# Redémarrer Studio
docker-compose restart weaviate-studio
```

### Problèmes de permissions (macOS)
```bash
# Donner les permissions au répertoire
sudo chown -R $(whoami) weaviate_data/
sudo chown -R $(whoami) weaviate_logs/
```

### Nettoyer complètement
```bash
# Arrêter et supprimer tout
./weaviate-docker.sh clean
docker system prune -f
```

## 🔄 Migration depuis l'Ancienne Configuration

### 1. Arrêter l'ancien conteneur
```bash
docker stop weaviate-local
docker rm weaviate-local
```

### 2. Démarrer la nouvelle configuration
```bash
./weaviate-docker.sh start
```

### 3. Mettre à jour le backend
Le fichier `.env` doit pointer vers `http://localhost:8080`

## 📊 Monitoring

### Health Checks
- Weaviate : Vérification toutes les 30s
- Studio : Dépend de Weaviate

### Logs
```bash
# Logs en temps réel
./weaviate-docker.sh logs

# Logs d'un service spécifique
./weaviate-docker.sh logs weaviate
```

### Métriques
```bash
# Statut des conteneurs
docker-compose ps

# Utilisation des ressources
docker stats
```

## 🎯 Utilisation avec le Projet

### 1. Démarrer Weaviate
```bash
./weaviate-docker.sh start
```

### 2. Démarrer le backend
```bash
./run_all.sh backend start
```

### 3. Démarrer le frontend
```bash
./run_all.sh frontend start
```

### 4. Accéder à l'application
- **Application** : http://localhost:3000
- **Weaviate Studio** : http://localhost:3001
- **API Backend** : http://localhost:8000

## 🔐 Sécurité

### Configuration Actuelle
- ✅ Accès anonyme activé (développement)
- ✅ Pas d'authentification (local uniquement)
- ✅ Réseau isolé Docker

### Pour la Production
- ❌ Désactiver l'accès anonyme
- ❌ Configurer l'authentification
- ❌ Utiliser HTTPS
- ❌ Limiter l'accès réseau

## 📚 Ressources

- [Documentation Weaviate](https://weaviate.io/developers/weaviate)
- [Weaviate Studio](https://studio.weaviate.io/)
- [Docker Compose](https://docs.docker.com/compose/)
- [API Reference](http://localhost:8080/v1/schema)


