# Guide de Démarrage Rapide 🚀

## Prérequis ✅

Avant de commencer, assurez-vous d'avoir :

1. **Python 3.11+** installé
2. **Un compte Anthropic** avec une clé API
3. **Un cluster Weaviate Cloud** (gratuit)

## Étape 1 : Configuration de Weaviate Cloud ☁️

1. Aller sur https://console.weaviate.cloud/
2. Créer un compte (gratuit)
3. Cliquer sur "Create Cluster"
4. Choisir "Sandbox" (gratuit, parfait pour démarrer)
5. Attendre que le cluster soit prêt (~1 minute)
6. Noter l'URL du cluster (ex: `https://xyz123.weaviate.network`)
7. Dans "Details" → "Authentication", générer une clé API
8. Noter la clé API

## Étape 2 : Configuration d'Anthropic 🤖

1. Aller sur https://console.anthropic.com/
2. Créer un compte
3. Aller dans "API Keys"
4. Créer une nouvelle clé
5. Noter la clé (commence par `sk-ant-api03-...`)

## Étape 3 : Installation du projet 💻

```bash
# 1. Aller dans le dossier du projet
cd /Users/serge.fantino/KMSF/weaviate

# 2. Créer l'environnement virtuel
python3 -m venv venv

# 3. Activer l'environnement
source venv/bin/activate

# 4. Installer les dépendances
pip install -r requirements.txt
```

## Étape 4 : Configuration des clés 🔑

```bash
# 1. Créer le fichier .env
cp env.template .env

# 2. Éditer le fichier .env
nano .env  # ou code .env avec VS Code
```

Remplir avec vos vraies valeurs :

```bash
ANTHROPIC_API_KEY=sk-ant-api03-votre-vraie-cle-ici
WEAVIATE_URL=https://votre-cluster-xyz.weaviate.network
WEAVIATE_API_KEY=votre-cle-weaviate-ici
```

Sauvegarder et quitter (Ctrl+O puis Ctrl+X dans nano)

## Étape 5 : Lancer l'assistant 🎉

```bash
# Option 1 : Avec le script (recommandé)
./run.sh

# Option 2 : Directement
python -m backend.main
```

## Premiers pas 👶

Une fois l'assistant lancé, essayez ces commandes :

```
Vous: aide
→ Affiche les commandes disponibles

Vous: Ajoute une tâche: acheter du pain demain
→ Crée une tâche avec date

Vous: Qu'est-ce que j'ai demain ?
→ Liste les tâches de demain

Vous: Montre-moi toutes mes tâches
→ Affiche toutes les tâches

Vous: Marque la tâche sur le pain comme terminée
→ Met à jour le statut

Vous: Supprime cette tâche
→ Supprime la tâche
```

## Commandes utiles 🛠️

- `aide` - Affiche l'aide
- `historique` - Montre l'historique de conversation
- `effacer` - Efface l'historique
- `quitter` - Quitte l'assistant

## Dépannage 🔧

### Erreur : "Variables d'environnement manquantes"
→ Vérifiez que le fichier `.env` existe et contient toutes les clés

### Erreur : "Connexion à Weaviate échouée"
→ Vérifiez que l'URL Weaviate est correcte et que le cluster est actif

### Erreur : "Anthropic API error"
→ Vérifiez que votre clé API Anthropic est valide et que vous avez des crédits

### L'environnement virtuel n'est pas activé
```bash
source venv/bin/activate
```

### Réinstaller les dépendances
```bash
pip install --upgrade -r requirements.txt
```

## Structure de données 📊

### Priorités
- `low` - Basse priorité
- `normal` - Priorité normale (défaut)
- `high` - Haute priorité
- `urgent` - Urgent

### Statuts
- `todo` - À faire (défaut)
- `in_progress` - En cours
- `done` - Terminée

### Formats de dates supportés
- Relatif : "aujourd'hui", "demain", "après-demain"
- Jours : "lundi", "mardi", "mercredi", etc.
- Relatif numérique : "dans 3 jours", "dans 2 semaines"
- Heures : "10h", "14h30", "demain à 15h"
- Dates : "15/10/2025", "2025-10-15"

## Exemples d'utilisation 💡

```
# Création de tâches
"Ajoute une tâche: appeler Marie demain à 10h"
"Je dois faire les courses aujourd'hui"
"Rappelle-moi de payer la facture vendredi"

# Recherche
"Qu'est-ce que j'ai aujourd'hui ?"
"Montre-moi mes tâches urgentes"
"Qu'est-ce qui concerne Marie ?"
"Liste les tâches de la semaine"

# Modification
"Marque la tâche sur Marie comme terminée"
"Déplace ma réunion à lundi"
"Change la priorité de la facture à urgent"
"Ajoute le tag 'travail' à cette tâche"

# Suppression
"Supprime la tâche d'achat"
"Annule la réunion de demain"
```

## Logs 📝

Les logs sont sauvegardés dans `assistant.log` pour le débogage.

## Support 🆘

En cas de problème :
1. Vérifiez les logs dans `assistant.log`
2. Consultez la documentation complète dans `ARCHITECTURE_TECHNIQUE.md`
3. Vérifiez que vos clés API sont valides

## Prochaines étapes 🎯

Une fois familiarisé avec l'assistant :
- Explorez les fonctionnalités avancées (tags, contextes, priorités)
- Consultez `SPECIFICATIONS_FONCTIONNELLES.md` pour voir toutes les capacités
- Personnalisez le système prompt dans `backend/assistant/claude_client.py`

Bon usage ! 🎉

