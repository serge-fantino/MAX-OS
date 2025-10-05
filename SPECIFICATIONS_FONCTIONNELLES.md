# Spécifications Fonctionnelles - Assistant Conversationnel avec Mémoire

## 1. Vue d'ensemble

### 1.1 Objectif
Créer un assistant conversationnel intelligent capable de gérer une todo list complète via dialogue en langage naturel, utilisant Weaviate comme base de données vectorielle et Claude Sonnet pour le traitement du langage naturel.

### 1.2 Principe
L'utilisateur interagit avec l'assistant uniquement par dialogue. L'assistant comprend les intentions, manipule les données et fournit des réponses contextualisées grâce à sa mémoire persistante.

## 2. Fonctionnalités Principales

### 2.1 Gestion des Tâches

#### 2.1.1 Création de tâches
- **Entrée naturelle** : L'utilisateur peut créer des tâches de multiples façons
  - "Ajoute une tâche : appeler le client"
  - "Je dois acheter du lait demain"
  - "N'oublie pas que j'ai un rdv dentiste vendredi à 14h"
  
- **Extraction automatique** :
  - Titre/description de la tâche
  - Date et heure (si mentionnées)
  - Priorité (si mentionnée : urgent, important, normal)
  - Contexte/projet (si mentionné)
  - Tags ou catégories

- **Confirmation** : L'assistant confirme la création avec un résumé

#### 2.1.2 Consultation des tâches
- **Recherche flexible** :
  - "Quelles sont mes tâches d'aujourd'hui ?"
  - "Qu'est-ce que j'ai prévu cette semaine ?"
  - "Montre-moi les tâches urgentes"
  - "Qu'est-ce qui concerne le projet X ?"
  - "J'ai une tâche qui parle de client..."
  
- **Recherche sémantique** : Retrouver les tâches même avec des formulations différentes
  - "Qu'est-ce que je dois acheter ?" → retrouve "acheter du lait"
  
- **Filtres multiples** :
  - Par statut (à faire, en cours, terminée)
  - Par date (aujourd'hui, cette semaine, ce mois, date spécifique)
  - Par priorité
  - Par contexte/projet
  - Par tag

#### 2.1.3 Modification des tâches
- **Mise à jour flexible** :
  - "Déplace la tâche d'appel client à lundi prochain"
  - "Marque la tâche d'achat de lait comme terminée"
  - "Change la priorité de la réunion à urgent"
  - "Ajoute le tag 'travail' à ma tâche de rapport"
  
- **Complétion partielle** :
  - "J'ai terminé mes courses"
  - "C'est fait pour le dentiste"

#### 2.1.4 Suppression des tâches
- **Suppression naturelle** :
  - "Supprime la tâche d'appel client"
  - "Annule mon rdv de demain"
  - "Oublie la tâche concernant le lait"
  
- **Confirmation** : Demander confirmation avant suppression

### 2.2 Gestion de la Mémoire et du Contexte

#### 2.2.1 Mémoire conversationnelle
- **Historique** : Garder trace des conversations récentes
- **Contexte** : Comprendre les références implicites
  - "Et celle de demain aussi" (référence à une tâche mentionnée)
  - "Change-la pour lundi" (référence au dernier élément discuté)

#### 2.2.2 Mémoire à long terme
- **Préférences** : Apprendre les habitudes de l'utilisateur
- **Contextes récurrents** : Identifier les projets, contextes fréquents
- **Patterns** : Détecter les routines et proposer des rappels

### 2.3 Intelligence et Proactivité

#### 2.3.1 Suggestions
- "Tu as 3 tâches urgentes aujourd'hui"
- "Ta tâche de demain n'a pas d'heure précise, veux-tu en définir une ?"

#### 2.3.2 Rappels
- "Tu n'as pas complété tes tâches d'hier, veux-tu les déplacer ?"

#### 2.3.3 Analyse
- "Voici un résumé de ta semaine..."
- "Tu as 5 tâches en retard"

## 3. Fonctionnalités Secondaires

### 3.1 Organisation

#### 3.1.1 Projets/Contextes
- Grouper les tâches par projets ou contextes
- "Crée un projet 'Déménagement'"
- "Ajoute cette tâche au projet X"

#### 3.1.2 Tags
- Système de tags flexible pour catégoriser
- Tags automatiques basés sur le contenu

### 3.2 Récurrence
- Gérer les tâches récurrentes
- "Tous les lundis, je dois faire les courses"

### 3.3 Export/Rapport
- "Donne-moi un résumé de mes tâches de la semaine"
- Export en format texte lisible

## 4. Cas d'Usage Typiques

### 4.1 Scénario 1 : Ajout rapide
```
Utilisateur : "Je dois appeler Marie demain à 10h"
Assistant : "J'ai ajouté la tâche 'Appeler Marie' pour demain à 10h00. 
             C'est noté !"
```

### 4.2 Scénario 2 : Recherche contextuelle
```
Utilisateur : "Qu'est-ce que j'ai prévu avec Marie ?"
Assistant : "Tu as une tâche prévue : 'Appeler Marie' demain à 10h00."
```

### 4.3 Scénario 3 : Modification
```
Utilisateur : "Finalement je vais appeler Marie après-midi"
Assistant : "J'ai modifié la tâche 'Appeler Marie'. 
             Nouvelle heure : demain à 14h00. C'est ça ?"
Utilisateur : "Oui parfait"
Assistant : "Parfait, c'est enregistré !"
```

### 4.4 Scénario 4 : Vue d'ensemble
```
Utilisateur : "Qu'est-ce que j'ai aujourd'hui ?"
Assistant : "Voici tes tâches pour aujourd'hui :
             1. [10h00] Appel d'équipe - Priorité haute
             2. [14h00] Finir le rapport - Priorité normale
             3. Acheter du pain - Pas d'heure définie
             
             Tu as 3 tâches au total."
```

## 5. Contraintes et Considérations

### 5.1 Contraintes techniques
- Temps de réponse < 2 secondes pour les requêtes simples
- Support des conversations en français et anglais
- Gestion des fuseaux horaires

### 5.2 Contraintes fonctionnelles
- Ne pas perdre de données (persistance garantie)
- Gérer les ambiguïtés avec des questions de clarification
- Protéger contre les suppressions accidentelles (confirmation)

### 5.3 Confidentialité
- Les données restent locales ou dans l'instance Weaviate de l'utilisateur
- Pas de partage de données sensibles

## 6. Évolutions Futures Possibles

### 6.1 Court terme
- Notifications push (si implémentation d'une app)
- Attachements de fichiers
- Sous-tâches

### 6.2 Moyen terme
- Collaboration (tâches partagées)
- Intégrations (calendrier, email)
- Analyse de productivité
- Templates de tâches

### 6.3 Long terme
- Agent autonome qui propose des optimisations
- Apprentissage des patterns personnels
- Prédiction de durée des tâches
- Planification automatique optimale

## 7. Métriques de Succès

- **Facilité d'usage** : L'utilisateur peut créer une tâche en une phrase
- **Précision** : > 95% de compréhension correcte des intentions
- **Pertinence** : Les recherches sémantiques retrouvent les bonnes tâches
- **Satisfaction** : L'utilisateur préfère cet outil à une todo list classique

