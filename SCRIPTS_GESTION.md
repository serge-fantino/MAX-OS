# 🚀 Scripts de Gestion - Weaviate Assistant

## 📋 **Scripts Disponibles**

### **1. 🛠️ `setup.sh` - Configuration Initiale**
```bash
./setup.sh
```
**Fonction** : Configuration complète de l'environnement
- ✅ Vérification des prérequis (Python, Node.js, npm)
- ✅ Création des environnements virtuels
- ✅ Installation des dépendances
- ✅ Configuration des répertoires
- ✅ Vérification du fichier .env

### **2. 🚀 `run_all.sh` - Gestion des Services**
```bash
./run_all.sh [COMMAND] [OPTIONS]
```
**Fonction** : Gestion complète de tous les services

---

## 🎯 **Commandes Principales**

### **🚀 Démarrage**
```bash
./run_all.sh start          # Démarrer tous les services
./run_all.sh s              # Alias court
```

### **🛑 Arrêt**
```bash
./run_all.sh stop           # Arrêter tous les services
./run_all.sh st             # Alias court
```

### **🔄 Redémarrage**
```bash
./run_all.sh restart        # Redémarrer tous les services
./run_all.sh r              # Alias court
```

### **📊 Statut**
```bash
./run_all.sh status         # Afficher le statut des services
./run_all.sh st             # Alias court
```

### **📝 Logs**
```bash
./run_all.sh logs           # Logs de tous les services
./run_all.sh logs backend   # Logs du backend uniquement
./run_all.sh logs frontend  # Logs du frontend uniquement
./run_all.sh logs mcp       # Logs du serveur MCP uniquement
```

---

## 🔧 **Gestion par Service**

### **Backend**
```bash
./run_all.sh backend start   # Démarrer le backend
./run_all.sh backend stop    # Arrêter le backend
./run_all.sh backend logs    # Voir les logs backend
```

### **Frontend**
```bash
./run_all.sh frontend start  # Démarrer le frontend
./run_all.sh frontend stop   # Arrêter le frontend
./run_all.sh frontend logs   # Voir les logs frontend
```

### **Serveur MCP**
```bash
./run_all.sh mcp start       # Démarrer le serveur MCP
./run_all.sh mcp stop        # Arrêter le serveur MCP
./run_all.sh mcp logs        # Voir les logs MCP
```

---

## 📱 **URLs d'Accès**

| **Service** | **URL** | **Description** |
|-------------|---------|-----------------|
| **Frontend** | http://localhost:3000 | Interface utilisateur |
| **Backend API** | http://localhost:8000 | API REST |
| **Backend Docs** | http://localhost:8000/docs | Documentation API |

---

## 🎨 **Fonctionnalités Avancées**

### **🔄 Arrêt Propre**
- **Signal SIGTERM** : Arrêt gracieux
- **Signal SIGKILL** : Arrêt forcé si nécessaire
- **Nettoyage automatique** : Suppression des fichiers PID

### **📊 Monitoring**
- **Vérification des ports** : Contrôle de disponibilité
- **Vérification des processus** : Statut en temps réel
- **Logs colorés** : Différenciation par service

### **🛡️ Gestion d'Erreurs**
- **Timeout de démarrage** : 30 secondes par service
- **Vérification des prérequis** : Python, Node.js, npm
- **Gestion des conflits** : Ports déjà utilisés

---

## 🚀 **Workflow Typique**

### **1. Configuration Initiale**
```bash
# Première fois seulement
./setup.sh
```

### **2. Démarrage Quotidien**
```bash
# Démarrer tous les services
./run_all.sh start

# Vérifier le statut
./run_all.sh status
```

### **3. Développement**
```bash
# Voir les logs en temps réel
./run_all.sh logs

# Redémarrer un service spécifique
./run_all.sh backend restart
```

### **4. Arrêt**
```bash
# Arrêter tous les services
./run_all.sh stop
```

---

## 🔍 **Dépannage**

### **Port Déjà Utilisé**
```bash
# Vérifier les ports
lsof -i :8000  # Backend
lsof -i :3000  # Frontend

# Arrêter les processus
./run_all.sh stop
```

### **Processus Zombie**
```bash
# Nettoyage manuel
pkill -f "python.*api_server"
pkill -f "npm run dev"
pkill -f "vite"
```

### **Logs d'Erreur**
```bash
# Voir les logs détaillés
./run_all.sh logs backend
./run_all.sh logs frontend
./run_all.sh logs mcp
```

---

## 📁 **Structure des Fichiers**

```
weaviate/
├── run_all.sh              # Script principal
├── setup.sh                # Configuration initiale
├── .backend.pid            # PID du backend
├── .frontend.pid           # PID du frontend
├── .mcp.pid               # PID du serveur MCP
└── logs/                   # Répertoire des logs
    ├── backend.log         # Logs du backend
    ├── frontend.log        # Logs du frontend
    └── mcp.log            # Logs du serveur MCP
```

---

## 🎉 **Avantages**

### **✅ Simplicité**
- **Une commande** pour tout gérer
- **Interface intuitive** avec couleurs
- **Gestion automatique** des processus

### **✅ Robustesse**
- **Arrêt propre** avec gestion des signaux
- **Vérification des ports** et processus
- **Gestion d'erreurs** complète

### **✅ Flexibilité**
- **Gestion globale** ou par service
- **Logs détaillés** pour le debug
- **Statut en temps réel**

### **✅ Productivité**
- **Démarrage rapide** de l'environnement
- **Monitoring intégré** des services
- **Workflow optimisé** pour le développement

---

## 🚀 **Résumé**

**Avec ces scripts, vous avez un contrôle total sur votre environnement de développement !**

- 🛠️ **`setup.sh`** : Configuration en une commande
- 🚀 **`run_all.sh`** : Gestion complète des services
- 📊 **Monitoring** : Statut et logs en temps réel
- 🛡️ **Robustesse** : Gestion d'erreurs et arrêt propre

**Parfait pour un développement efficace et professionnel !** 🎯
