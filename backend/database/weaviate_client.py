"""
Client Weaviate pour gérer la connexion et les opérations sur la base de données
"""
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.query import Filter, MetadataQuery, QueryReference, Sort
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
import logging

from backend.config import Config
from backend.database.schemas_with_refs import WeaviateSchemasWithRefs
from backend.database.schemas import WeaviateSchemas
from backend.database.reference_helpers import (
    get_task_references,
    get_event_references,
    enrich_task_with_references,
    enrich_event_with_references
)

logger = logging.getLogger(__name__)


class WeaviateClient:
    """Client pour interagir avec Weaviate"""
    
    def __init__(self):
        """Initialise la connexion à Weaviate Cloud"""
        self.client = None
        self._connect()
    
    def _connect(self):
        """Établit la connexion à Weaviate"""
        try:
            # Utiliser la connexion appropriée selon l'URL
            if Config.WEAVIATE_URL.startswith('http://localhost'):
                # Connexion locale sans authentification
                # Extraire juste l'host:port de l'URL
                url_parts = Config.WEAVIATE_URL.replace('http://', '').split(':')
                host = url_parts[0]
                port = int(url_parts[1]) if len(url_parts) > 1 else 8080
                self.client = weaviate.connect_to_local(
                    host=host,
                    port=port
                )
            else:
                # Connexion cloud avec authentification
                self.client = weaviate.connect_to_weaviate_cloud(
                    cluster_url=Config.WEAVIATE_URL,
                    auth_credentials=Auth.api_key(Config.WEAVIATE_API_KEY)
                )
            logger.info("✅ Connexion à Weaviate établie")
            
            # Initialiser le schéma si nécessaire
            self._ensure_schema_exists()
            
        except Exception as e:
            logger.error(f"❌ Erreur de connexion à Weaviate: {e}")
            raise
    
    def _setup_collections(self):
        """
        Crée les collections si elles n'existent pas déjà
        
        Note: Cette méthode est NON-DESTRUCTIVE
        - Elle crée uniquement les collections qui n'existent pas
        - Elle NE supprime JAMAIS les collections existantes
        - Les données existantes sont toujours préservées
        
        Pour ajouter des propriétés à une collection existante, Weaviate 
        les créera automatiquement avec des valeurs vides pour les objets existants.
        """
        try:
            # Vérifier et créer la collection Task
            if not self.client.collections.exists("Task"):
                schema = WeaviateSchemas.get_task_schema()
                # Utiliser create_from_dict avec le schéma complet
                self.client.collections.create_from_dict(schema)
                logger.info("✅ Collection 'Task' créée")
            else:
                logger.info("ℹ️  Collection 'Task' existe déjà (données préservées)")
            
            # Vérifier et créer la collection Conversation
            if not self.client.collections.exists("Conversation"):
                schema = WeaviateSchemas.get_conversation_schema()
                self.client.collections.create_from_dict(schema)
                logger.info("✅ Collection 'Conversation' créée")
            else:
                logger.info("ℹ️  Collection 'Conversation' existe déjà (données préservées)")
            
            # Vérifier et créer la collection Project
            if not self.client.collections.exists("Project"):
                schema = WeaviateSchemas.get_project_schema()
                self.client.collections.create_from_dict(schema)
                logger.info("✅ Collection 'Project' créée")
            else:
                logger.info("ℹ️  Collection 'Project' existe déjà (données préservées)")
            
            # Vérifier et créer la collection Person
            if not self.client.collections.exists("Person"):
                schema = WeaviateSchemas.get_person_schema()
                self.client.collections.create_from_dict(schema)
                logger.info("✅ Collection 'Person' créée")
            else:
                logger.info("ℹ️  Collection 'Person' existe déjà (données préservées)")
            
            # Vérifier et créer la collection Location
            if not self.client.collections.exists("Location"):
                schema = WeaviateSchemas.get_location_schema()
                self.client.collections.create_from_dict(schema)
                logger.info("✅ Collection 'Location' créée")
            else:
                logger.info("ℹ️  Collection 'Location' existe déjà (données préservées)")
            
            # Vérifier et créer la collection Event
            if not self.client.collections.exists("Event"):
                schema = WeaviateSchemas.get_event_schema()
                self.client.collections.create_from_dict(schema)
                logger.info("✅ Collection 'Event' créée")
            else:
                logger.info("ℹ️  Collection 'Event' existe déjà (données préservées)")
                
            # Vérifier et créer la collection Mindmap
            if not self.client.collections.exists("Mindmap"):
                schema = WeaviateSchemas.get_mindmap_schema()
                self.client.collections.create_from_dict(schema)
                logger.info("✅ Collection 'Mindmap' créée")
            else:
                logger.info("ℹ️  Collection 'Mindmap' existe déjà (données préservées)")
                
        except Exception as e:
            logger.error(f"❌ Erreur lors de la création des collections: {e}")
            raise
    
    def close(self):
        """Ferme la connexion à Weaviate"""
        if self.client:
            self.client.close()
            logger.info("Connexion à Weaviate fermée")
    
    # ==================== OPÉRATIONS SUR LES TÂCHES ====================
    
    def create_task(
        self,
        title: str,
        description: Optional[str] = None,
        due_date: Optional[datetime] = None,
        priority: str = "normal",
        status: str = "todo",
        tags: Optional[List[str]] = None,
        context: Optional[str] = None,
        project_id: Optional[str] = None,
        person_ids: Optional[List[str]] = None,
        location: Optional[str] = None,
        location_id: Optional[str] = None,
        is_recurring: bool = False,
        recurrence_rule: Optional[str] = None
    ) -> str:
        """
        Crée une nouvelle tâche
        
        Returns:
            UUID de la tâche créée
        """
        try:
            tasks = self.client.collections.get("Task")
            
            # Dates avec timezone UTC
            now = datetime.now(timezone.utc)
            
            properties = {
                "title": title,
                "description": description or "",
                "status": status,
                "priority": priority,
                "created_at": now,
                "updated_at": now,
                "tags": tags or [],
                "context": context or "",
                "project_id": project_id or "",
                "person_ids": person_ids or [],
                "location": location or "",
                "location_id": location_id or "",
                "is_recurring": is_recurring,
                "recurrence_rule": recurrence_rule or ""
            }
            
            if due_date:
                # Ajouter timezone si absent
                if due_date.tzinfo is None:
                    due_date = due_date.replace(tzinfo=timezone.utc)
                properties["due_date"] = due_date
            
            # Préparer les références cross-collection
            references = {}
            if project_id:
                references['project'] = project_id
            if person_ids and len(person_ids) > 0:
                references['persons'] = person_ids
            if location_id:
                references['locationRef'] = location_id
            
            # Créer la tâche avec propriétés ET références
            uuid = tasks.data.insert(
                properties=properties,
                references=references if references else None
            )
            
            logger.info(f"✅ Tâche créée: {title} (ID: {uuid})")
            if references:
                logger.info(f"  🔗 Avec références: {list(references.keys())}")
            
            return str(uuid)
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la création de la tâche: {e}")
            raise
    
    def search_tasks(
        self,
        query: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        context: Optional[str] = None,
        tags: Optional[List[str]] = None,
        date_start: Optional[datetime] = None,
        date_end: Optional[datetime] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Recherche des tâches avec filtres et recherche sémantique
        
        Args:
            query: Requête en langage naturel pour recherche sémantique
            status: Filtrer par statut (todo, in_progress, done)
            priority: Filtrer par priorité
            context: Filtrer par contexte
            tags: Filtrer par tags
            date_start: Date de début pour filtrer les tâches
            date_end: Date de fin pour filtrer les tâches
            limit: Nombre maximum de résultats
        
        Returns:
            Liste de tâches correspondantes
        """
        try:
            tasks = self.client.collections.get("Task")
            
            # Construire les filtres
            filters = []
            
            if status and status != "all":
                filters.append(Filter.by_property("status").equal(status))
            
            if priority:
                filters.append(Filter.by_property("priority").equal(priority))
            
            if context:
                filters.append(Filter.by_property("context").equal(context))
            
            if tags:
                for tag in tags:
                    filters.append(Filter.by_property("tags").contains_any([tag]))
            
            if date_start:
                filters.append(
                    Filter.by_property("due_date").greater_or_equal(date_start)
                )
            
            if date_end:
                filters.append(
                    Filter.by_property("due_date").less_or_equal(date_end)
                )
            
            # Combiner les filtres
            combined_filter = None
            if filters:
                combined_filter = filters[0]
                for f in filters[1:]:
                    combined_filter = combined_filter & f
            
            # Exécuter la requête avec références enrichies
            if query:
                # Recherche par mots-clés BM25 (pas de vectorisation nécessaire)
                response = tasks.query.bm25(
                    query=query,
                    limit=limit,
                    filters=combined_filter,
                    return_metadata=MetadataQuery(score=True),
                    return_references=get_task_references()  # ✨ Enrichissement automatique
                )
            else:
                # Simple filtrage sans recherche sémantique
                response = tasks.query.fetch_objects(
                    limit=limit,
                    filters=combined_filter,
                    return_references=get_task_references()  # ✨ Enrichissement automatique
                )
            
            # Formater les résultats avec enrichissement automatique
            results = []
            for obj in response.objects:
                # ✨ Utilisation du helper pour enrichir avec les références
                task = enrich_task_with_references(obj)
                
                # Ajouter le score de pertinence si disponible
                if hasattr(obj.metadata, 'score') and obj.metadata.score is not None:
                    task["relevance_score"] = obj.metadata.score
                
                results.append(task)
            
            logger.info(f"🔍 Recherche effectuée: {len(results)} tâche(s) trouvée(s)")
            return results
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la recherche: {e}")
            raise
    
    def get_task_by_id(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Récupère une tâche par son ID avec références enrichies"""
        try:
            tasks = self.client.collections.get("Task")
            obj = tasks.query.fetch_object_by_id(
                task_id,
                return_references=get_task_references()  # ✨ Enrichissement automatique
            )
            
            if obj:
                return enrich_task_with_references(obj)  # ✨ Utilisation du helper
            return None
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la récupération de la tâche: {e}")
            raise
    
    def update_task(self, task_id: str, updates: Dict[str, Any]) -> bool:
        """
        Met à jour une tâche existante (avec support des références cross-collection)
        
        Args:
            task_id: UUID de la tâche
            updates: Dictionnaire des champs à mettre à jour
        
        Returns:
            True si la mise à jour a réussi
        """
        try:
            tasks = self.client.collections.get("Task")
            
            logger.info(f"🔄 Mise à jour tâche {task_id} avec: {updates}")
            
            # Copier toutes les propriétés (y compris project_id, person_ids, location_id pour compatibilité)
            properties = {}
            for k, v in updates.items():
                properties[k] = v
            
            properties["updated_at"] = datetime.now(timezone.utc)
            
            logger.info(f"  📝 Propriétés à mettre à jour: {properties}")
            
            # Préparer les références cross-collection
            references = {}
            
            if 'project_id' in updates:
                if updates['project_id']:
                    references['project'] = updates['project_id']
                    logger.info(f"  ✅ Référence projet: {updates['project_id']}")
                else:
                    references['project'] = []  # Vide = suppression
                    logger.info(f"  🗑️ Suppression référence projet")
            
            if 'person_ids' in updates:
                if updates['person_ids']:
                    references['persons'] = updates['person_ids']
                    logger.info(f"  ✅ Références personnes: {updates['person_ids']}")
                else:
                    references['persons'] = []  # Vide = suppression
                    logger.info(f"  🗑️ Suppression références personnes")
            
            if 'location_id' in updates:
                if updates['location_id']:
                    references['locationRef'] = updates['location_id']
                    logger.info(f"  ✅ Référence lieu: {updates['location_id']}")
                else:
                    references['locationRef'] = []  # Vide = suppression
                    logger.info(f"  🗑️ Suppression référence lieu")
            
            logger.info(f"  🔗 Références à mettre à jour: {references}")
            
            # Mettre à jour les propriétés
            tasks.data.update(
                uuid=task_id,
                properties=properties
            )
            
            # Mettre à jour les références séparément (Weaviate ne supporte pas references dans update)
            if 'project_id' in updates:
                # D'abord supprimer toutes les références projet existantes
                try:
                    tasks.data.reference_delete(from_uuid=task_id, from_property="project")
                except:
                    pass  # Ignore si pas de référence existante
                
                # Puis ajouter la nouvelle si elle existe
                if updates['project_id']:
                    tasks.data.reference_add(
                        from_uuid=task_id,
                        from_property="project",
                        to=updates['project_id']
                    )
                    logger.info(f"  ✅ Référence projet ajoutée: {updates['project_id']}")
            
            if 'person_ids' in updates:
                # Supprimer toutes les références personnes existantes
                try:
                    tasks.data.reference_delete(from_uuid=task_id, from_property="persons")
                except:
                    pass
                
                # Ajouter les nouvelles
                if updates['person_ids']:
                    for person_id in updates['person_ids']:
                        tasks.data.reference_add(
                            from_uuid=task_id,
                            from_property="persons",
                            to=person_id
                        )
                    logger.info(f"  ✅ Références personnes ajoutées: {updates['person_ids']}")
            
            if 'location_id' in updates:
                # Supprimer la référence lieu existante
                try:
                    tasks.data.reference_delete(from_uuid=task_id, from_property="locationRef")
                except:
                    pass
                
                # Ajouter la nouvelle
                if updates['location_id']:
                    tasks.data.reference_add(
                        from_uuid=task_id,
                        from_property="locationRef",
                        to=updates['location_id']
                    )
                    logger.info(f"  ✅ Référence lieu ajoutée: {updates['location_id']}")
            
            logger.info(f"✅ Tâche mise à jour avec succès: {task_id}")
            
            # Récupérer la tâche mise à jour pour vérifier
            updated_task = self.get_task_by_id(task_id)
            logger.info(f"  📊 Tâche après mise à jour: project={updated_task.get('project')}, persons={updated_task.get('persons')}, locationRef={updated_task.get('locationRef')}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la mise à jour: {e}")
            logger.exception("Détails de l'erreur:")
            raise
    
    def delete_task(self, task_id: str) -> bool:
        """
        Supprime une tâche
        
        Args:
            task_id: UUID de la tâche à supprimer
        
        Returns:
            True si la suppression a réussi
        """
        try:
            tasks = self.client.collections.get("Task")
            tasks.data.delete_by_id(task_id)
            
            logger.info(f"✅ Tâche supprimée: {task_id}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la suppression: {e}")
            raise
    
    # ==================== OPÉRATIONS SUR LES CONVERSATIONS ====================
    
    def save_conversation(
        self,
        user_message: str,
        assistant_message: str,
        summary: Optional[str] = None,
        key_points: Optional[List[str]] = None,
        related_task_ids: Optional[List[str]] = None
    ) -> str:
        """
        Sauvegarde un échange de conversation
        
        Returns:
            UUID de la conversation sauvegardée
        """
        try:
            conversations = self.client.collections.get("Conversation")
            
            properties = {
                "timestamp": datetime.now(timezone.utc),
                "user_message": user_message,
                "assistant_message": assistant_message,
                "summary": summary or "",
                "key_points": key_points or [],
                "related_task_ids": related_task_ids or []
            }
            
            uuid = conversations.data.insert(properties)
            logger.info(f"✅ Conversation sauvegardée (ID: {uuid})")
            
            return str(uuid)
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la sauvegarde de la conversation: {e}")
            raise
    
    def search_conversations(
        self,
        query: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Recherche dans l'historique des conversations
        
        Args:
            query: Requête de recherche
            limit: Nombre de résultats
        
        Returns:
            Liste des conversations pertinentes
        """
        try:
            conversations = self.client.collections.get("Conversation")
            
            response = conversations.query.bm25(
                query=query,
                limit=limit,
                return_metadata=MetadataQuery(score=True)
            )
            
            results = []
            for obj in response.objects:
                conv = {
                    "id": str(obj.uuid),
                    "timestamp": obj.properties.get("timestamp"),
                    "user_message": obj.properties.get("user_message"),
                    "assistant_message": obj.properties.get("assistant_message"),
                    "summary": obj.properties.get("summary"),
                    "key_points": obj.properties.get("key_points", []),
                    "related_task_ids": obj.properties.get("related_task_ids", [])
                }
                
                if hasattr(obj.metadata, 'score') and obj.metadata.score is not None:
                    conv["relevance_score"] = obj.metadata.score
                
                results.append(conv)
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la recherche de conversations: {e}")
            raise
    
    def get_recent_conversations(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Récupère les conversations récentes
        
        Args:
            limit: Nombre de conversations à récupérer
        
        Returns:
            Liste des conversations récentes
        """
        try:
            conversations = self.client.collections.get("Conversation")
            
            response = conversations.query.fetch_objects(
                limit=limit,
                sort=Sort.by_property("timestamp", ascending=False)
            )
            
            results = []
            for obj in response.objects:
                conv = {
                    "id": str(obj.uuid),
                    "timestamp": obj.properties.get("timestamp"),
                    "user_message": obj.properties.get("user_message"),
                    "assistant_message": obj.properties.get("assistant_message"),
                    "summary": obj.properties.get("summary"),
                    "key_points": obj.properties.get("key_points", []),
                    "related_task_ids": obj.properties.get("related_task_ids", [])
                }
                results.append(conv)
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la récupération des conversations: {e}")
            raise
    
    # ==================== OPÉRATIONS SUR LES PROJETS ====================
    
    def create_project(
        self,
        name: str,
        description: Optional[str] = None,
        status: str = "active",
        priority: str = "normal",
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        tags: Optional[List[str]] = None,
        color: Optional[str] = None,
        notes: Optional[str] = None
    ) -> str:
        """Crée un nouveau projet"""
        try:
            projects = self.client.collections.get("Project")
            
            now = datetime.now(timezone.utc)
            properties = {
                "name": name,
                "description": description or "",
                "status": status,
                "priority": priority,
                "created_at": now,
                "updated_at": now,
                "tags": tags or [],
                "color": color or "",
                "notes": notes or ""
            }
            
            if start_date:
                if start_date.tzinfo is None:
                    start_date = start_date.replace(tzinfo=timezone.utc)
                properties["start_date"] = start_date
            
            if end_date:
                if end_date.tzinfo is None:
                    end_date = end_date.replace(tzinfo=timezone.utc)
                properties["end_date"] = end_date
            
            uuid = projects.data.insert(properties)
            logger.info(f"✅ Projet créé: {name} (ID: {uuid})")
            
            return str(uuid)
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la création du projet: {e}")
            raise
    
    def search_projects(
        self,
        query: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        tags: Optional[List[str]] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Recherche des projets"""
        try:
            projects = self.client.collections.get("Project")
            
            filters = []
            if status:
                filters.append(Filter.by_property("status").equal(status))
            if priority:
                filters.append(Filter.by_property("priority").equal(priority))
            if tags:
                for tag in tags:
                    filters.append(Filter.by_property("tags").contains_any([tag]))
            
            combined_filter = None
            if filters:
                combined_filter = filters[0]
                for f in filters[1:]:
                    combined_filter = combined_filter & f
            
            if query:
                response = projects.query.bm25(
                    query=query,
                    limit=limit,
                    filters=combined_filter
                )
            else:
                response = projects.query.fetch_objects(
                    limit=limit,
                    filters=combined_filter
                )
            
            results = []
            for obj in response.objects:
                results.append({
                    "id": str(obj.uuid),
                    "name": obj.properties.get("name"),
                    "description": obj.properties.get("description"),
                    "status": obj.properties.get("status"),
                    "priority": obj.properties.get("priority"),
                    "start_date": obj.properties.get("start_date"),
                    "end_date": obj.properties.get("end_date"),
                    "tags": obj.properties.get("tags", []),
                    "color": obj.properties.get("color"),
                    "notes": obj.properties.get("notes")
                })
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la recherche de projets: {e}")
            raise
    
    def get_project_by_id(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Récupère un projet par son ID"""
        try:
            projects = self.client.collections.get("Project")
            obj = projects.query.fetch_object_by_id(project_id)
            
            if obj:
                return {
                    "id": str(obj.uuid),
                    "name": obj.properties.get("name"),
                    "description": obj.properties.get("description"),
                    "status": obj.properties.get("status"),
                    "priority": obj.properties.get("priority"),
                    "start_date": obj.properties.get("start_date"),
                    "end_date": obj.properties.get("end_date"),
                    "tags": obj.properties.get("tags", []),
                    "color": obj.properties.get("color"),
                    "notes": obj.properties.get("notes"),
                    "created_at": obj.properties.get("created_at"),
                    "updated_at": obj.properties.get("updated_at")
                }
            return None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du projet: {str(e)}")
            return None

    def update_project(self, project_id: str, updates: Dict[str, Any]) -> bool:
        """Met à jour un projet"""
        try:
            projects = self.client.collections.get("Project")
            
            # Préparer les mises à jour
            properties = {}
            for key, value in updates.items():
                if key not in ['id', 'created_at']:  # Ne pas mettre à jour ces champs
                    properties[key] = value
            
            # Ajouter updated_at
            properties['updated_at'] = datetime.now(timezone.utc)
            
            # Mettre à jour l'objet
            projects.data.update(
                uuid=project_id,
                properties=properties
            )
            
            logger.info(f"✏️ Projet mis à jour: {project_id}")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour du projet: {str(e)}")
            return False
    
    def delete_project(self, project_id: str) -> bool:
        """Supprime un projet"""
        try:
            projects = self.client.collections.get("Project")
            projects.data.delete_by_id(project_id)
            logger.info(f"🗑️ Projet supprimé: {project_id}")
            return True
        except Exception as e:
            logger.error(f"❌ Erreur lors de la suppression du projet: {e}")
            raise
    
    # ==================== OPÉRATIONS SUR LES PERSONNES ====================
    
    def create_person(
        self,
        name: str,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        role: Optional[str] = None,
        company: Optional[str] = None,
        notes: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> str:
        """Crée une nouvelle personne"""
        try:
            people = self.client.collections.get("Person")
            
            now = datetime.now(timezone.utc)
            properties = {
                "name": name,
                "email": email or "",
                "phone": phone or "",
                "role": role or "",
                "company": company or "",
                "notes": notes or "",
                "tags": tags or [],
                "created_at": now,
                "updated_at": now
            }
            
            uuid = people.data.insert(properties)
            logger.info(f"✅ Personne créée: {name} (ID: {uuid})")
            
            return str(uuid)
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la création de la personne: {e}")
            raise
    
    def search_people(
        self,
        query: Optional[str] = None,
        role: Optional[str] = None,
        company: Optional[str] = None,
        tags: Optional[List[str]] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Recherche des personnes"""
        try:
            people = self.client.collections.get("Person")
            
            filters = []
            if role:
                filters.append(Filter.by_property("role").equal(role))
            if company:
                filters.append(Filter.by_property("company").equal(company))
            if tags:
                for tag in tags:
                    filters.append(Filter.by_property("tags").contains_any([tag]))
            
            combined_filter = None
            if filters:
                combined_filter = filters[0]
                for f in filters[1:]:
                    combined_filter = combined_filter & f
            
            if query:
                response = people.query.bm25(
                    query=query,
                    limit=limit,
                    filters=combined_filter
                )
            else:
                response = people.query.fetch_objects(
                    limit=limit,
                    filters=combined_filter
                )
            
            results = []
            for obj in response.objects:
                results.append({
                    "id": str(obj.uuid),
                    "name": obj.properties.get("name"),
                    "email": obj.properties.get("email"),
                    "phone": obj.properties.get("phone"),
                    "role": obj.properties.get("role"),
                    "company": obj.properties.get("company"),
                    "notes": obj.properties.get("notes"),
                    "tags": obj.properties.get("tags", [])
                })
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la recherche de personnes: {e}")
            raise
    
    def get_person_by_id(self, person_id: str) -> Optional[Dict[str, Any]]:
        """Récupère une personne par son ID"""
        try:
            people = self.client.collections.get("Person")
            obj = people.query.fetch_object_by_id(person_id)
            
            if obj:
                return {
                    "id": str(obj.uuid),
                    "name": obj.properties.get("name"),
                    "email": obj.properties.get("email"),
                    "phone": obj.properties.get("phone"),
                    "role": obj.properties.get("role"),
                    "company": obj.properties.get("company"),
                    "notes": obj.properties.get("notes"),
                    "tags": obj.properties.get("tags", []),
                    "created_at": obj.properties.get("created_at"),
                    "updated_at": obj.properties.get("updated_at")
                }
            return None
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la récupération de la personne: {e}")
            return None

    def update_person(self, person_id: str, updates: Dict[str, Any]) -> bool:
        """Met à jour une personne"""
        try:
            people = self.client.collections.get("Person")
            
            # Préparer les mises à jour
            properties = {}
            for key, value in updates.items():
                if key not in ['id', 'created_at']:
                    properties[key] = value
            
            # Ajouter updated_at
            properties['updated_at'] = datetime.now(timezone.utc)
            
            # Mettre à jour l'objet
            people.data.update(
                uuid=person_id,
                properties=properties
            )
            
            logger.info(f"✏️ Personne mise à jour: {person_id}")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour de la personne: {str(e)}")
            return False
    
    def delete_person(self, person_id: str) -> bool:
        """Supprime une personne"""
        try:
            people = self.client.collections.get("Person")
            people.data.delete_by_id(person_id)
            logger.info(f"🗑️ Personne supprimée: {person_id}")
            return True
        except Exception as e:
            logger.error(f"❌ Erreur lors de la suppression de la personne: {e}")
            raise
    
    # ==================== OPÉRATIONS SUR LES LIEUX ====================
    
    def create_location(
        self,
        name: str,
        address: Optional[str] = None,
        type: Optional[str] = None,
        city: Optional[str] = None,
        postal_code: Optional[str] = None,
        country: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        notes: Optional[str] = None,
        tags: Optional[List[str]] = None,
        is_favorite: bool = False
    ) -> str:
        """Crée un nouveau lieu"""
        try:
            locations = self.client.collections.get("Location")
            
            now = datetime.now(timezone.utc)
            properties = {
                "name": name,
                "address": address or "",
                "type": type or "",
                "city": city or "",
                "postal_code": postal_code or "",
                "country": country or "France",
                "latitude": latitude or 0.0,
                "longitude": longitude or 0.0,
                "notes": notes or "",
                "tags": tags or [],
                "is_favorite": is_favorite,
                "created_at": now,
                "updated_at": now
            }
            
            uuid = locations.data.insert(properties)
            logger.info(f"✅ Lieu créé: {name} (ID: {uuid})")
            
            return str(uuid)
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la création du lieu: {e}")
            raise
    
    def search_locations(
        self,
        query: Optional[str] = None,
        type: Optional[str] = None,
        city: Optional[str] = None,
        is_favorite: Optional[bool] = None,
        tags: Optional[List[str]] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Recherche des lieux"""
        try:
            locations = self.client.collections.get("Location")
            
            filters = []
            if type:
                filters.append(Filter.by_property("type").equal(type))
            if city:
                filters.append(Filter.by_property("city").equal(city))
            if is_favorite is not None:
                filters.append(Filter.by_property("is_favorite").equal(is_favorite))
            if tags:
                for tag in tags:
                    filters.append(Filter.by_property("tags").contains_any([tag]))
            
            combined_filter = None
            if filters:
                combined_filter = filters[0]
                for f in filters[1:]:
                    combined_filter = combined_filter & f
            
            if query:
                response = locations.query.bm25(
                    query=query,
                    limit=limit,
                    filters=combined_filter
                )
            else:
                response = locations.query.fetch_objects(
                    limit=limit,
                    filters=combined_filter
                )
            
            results = []
            for obj in response.objects:
                results.append({
                    "id": str(obj.uuid),
                    "name": obj.properties.get("name"),
                    "address": obj.properties.get("address"),
                    "type": obj.properties.get("type"),
                    "city": obj.properties.get("city"),
                    "postal_code": obj.properties.get("postal_code"),
                    "country": obj.properties.get("country"),
                    "latitude": obj.properties.get("latitude"),
                    "longitude": obj.properties.get("longitude"),
                    "notes": obj.properties.get("notes"),
                    "tags": obj.properties.get("tags", []),
                    "is_favorite": obj.properties.get("is_favorite", False)
                })
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la recherche de lieux: {e}")
            raise
    
    def get_location_by_id(self, location_id: str) -> Optional[Dict[str, Any]]:
        """Récupère un lieu par son ID"""
        try:
            locations = self.client.collections.get("Location")
            obj = locations.query.fetch_object_by_id(location_id)
            
            if obj:
                return {
                    "id": str(obj.uuid),
                    "name": obj.properties.get("name"),
                    "address": obj.properties.get("address"),
                    "type": obj.properties.get("type"),
                    "city": obj.properties.get("city"),
                    "postal_code": obj.properties.get("postal_code"),
                    "country": obj.properties.get("country"),
                    "latitude": obj.properties.get("latitude"),
                    "longitude": obj.properties.get("longitude"),
                    "notes": obj.properties.get("notes"),
                    "tags": obj.properties.get("tags", []),
                    "is_favorite": obj.properties.get("is_favorite", False),
                    "created_at": obj.properties.get("created_at"),
                    "updated_at": obj.properties.get("updated_at")
                }
            return None
        except Exception as e:
            logger.error(f"❌ Erreur lors de la récupération du lieu: {e}")
            return None

    def update_location(self, location_id: str, updates: Dict[str, Any]) -> bool:
        """Met à jour un lieu"""
        try:
            locations = self.client.collections.get("Location")
            
            # Préparer les mises à jour
            properties = {}
            for key, value in updates.items():
                if key not in ['id', 'created_at']:
                    properties[key] = value
            
            # Ajouter updated_at
            properties['updated_at'] = datetime.now(timezone.utc)
            
            # Mettre à jour l'objet
            locations.data.update(
                uuid=location_id,
                properties=properties
            )
            
            logger.info(f"✏️ Lieu mis à jour: {location_id}")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour du lieu: {str(e)}")
            return False
    
    def delete_location(self, location_id: str) -> bool:
        """Supprime un lieu"""
        try:
            locations = self.client.collections.get("Location")
            locations.data.delete_by_id(location_id)
            logger.info(f"🗑️ Lieu supprimé: {location_id}")
            return True
        except Exception as e:
            logger.error(f"❌ Erreur lors de la suppression du lieu: {e}")
            raise
    
    # ===== EVENT OPERATIONS =====
    
    def create_event(self, title: str, start_date: datetime, end_date: datetime,
                    description: Optional[str] = None, event_type: str = "meeting",
                    location: Optional[str] = None, location_id: Optional[str] = None,
                    project_id: Optional[str] = None, person_ids: Optional[List[str]] = None,
                    organizer: Optional[str] = None, status: str = "confirmed",
                    tags: Optional[List[str]] = None, notes: Optional[str] = None) -> str:
        """
        Crée un nouvel événement
        
        Args:
            title: Titre de l'événement
            start_date: Date/heure de début (timezone-aware)
            end_date: Date/heure de fin (timezone-aware)
            description: Description de l'événement
            event_type: Type (meeting, rdv, conference, etc.)
            location: Lieu textuel
            location_id: ID du lieu référencé
            project_id: ID du projet associé
            person_ids: Liste des IDs des participants
            organizer: Nom de l'organisateur
            status: Statut (confirmed, tentative, cancelled)
            tags: Tags associés
            notes: Notes supplémentaires
        
        Returns:
            UUID de l'événement créé
        """
        # Assurer que les dates sont timezone-aware
        if start_date.tzinfo is None:
            start_date = start_date.replace(tzinfo=timezone.utc)
        if end_date.tzinfo is None:
            end_date = end_date.replace(tzinfo=timezone.utc)
        
        # Calculer la durée
        duration_minutes = int((end_date - start_date).total_seconds() / 60)
        
        now = datetime.now(timezone.utc)
        
        properties = {
            "title": title,
            "description": description,
            "event_type": event_type,
            "start_date": start_date,
            "end_date": end_date,
            "duration_minutes": duration_minutes,
            "location": location,
            "location_id": location_id,
            "project_id": project_id,
            "person_ids": person_ids or [],
            "organizer": organizer,
            "status": status,
            "is_recurring": False,
            "tags": tags or [],
            "notes": notes,
            "created_at": now,
            "updated_at": now
        }
        
        # Nettoyer les None
        properties = {k: v for k, v in properties.items() if v is not None}
        
        # Préparer les références cross-collection
        references = {}
        if project_id:
            references['project'] = project_id
        if person_ids and len(person_ids) > 0:
            references['participants'] = person_ids
        if location_id:
            references['locationRef'] = location_id
        
        collection = self.client.collections.get("Event")
        uuid = collection.data.insert(
            properties=properties,
            references=references if references else None
        )
        
        logger.info(f"✅ Événement créé: {title} ({uuid})")
        if references:
            logger.info(f"  🔗 Avec références: {list(references.keys())}")
        
        return str(uuid)
    
    def search_events(self, query: Optional[str] = None,
                     event_type: Optional[str] = None,
                     status: Optional[str] = "confirmed",
                     start_date_from: Optional[datetime] = None,
                     start_date_to: Optional[datetime] = None,
                     project_id: Optional[str] = None,
                     location_id: Optional[str] = None,
                     tags: Optional[List[str]] = None,
                     limit: int = 20) -> List[Dict[str, Any]]:
        """
        Recherche des événements
        
        Args:
            query: Requête de recherche textuelle
            event_type: Type d'événement
            status: Statut de l'événement
            start_date_from: Date de début minimale
            start_date_to: Date de début maximale
            project_id: Filtrer par projet
            location_id: Filtrer par lieu
            tags: Filtrer par tags
            limit: Nombre maximum de résultats
        
        Returns:
            Liste d'événements correspondants
        """
        collection = self.client.collections.get("Event")
        
        # Construire les filtres
        filters = []
        
        if event_type:
            filters.append(Filter.by_property("event_type").equal(event_type))
        
        if status:
            filters.append(Filter.by_property("status").equal(status))
        
        if start_date_from:
            if start_date_from.tzinfo is None:
                start_date_from = start_date_from.replace(tzinfo=timezone.utc)
            filters.append(Filter.by_property("start_date").greater_or_equal(start_date_from))
        
        if start_date_to:
            if start_date_to.tzinfo is None:
                start_date_to = start_date_to.replace(tzinfo=timezone.utc)
            filters.append(Filter.by_property("start_date").less_or_equal(start_date_to))
        
        if project_id:
            filters.append(Filter.by_property("project_id").equal(project_id))
        
        if location_id:
            filters.append(Filter.by_property("location_id").equal(location_id))
        
        # Combiner les filtres
        combined_filter = None
        if filters:
            combined_filter = filters[0]
            for f in filters[1:]:
                combined_filter = combined_filter & f
        
        # Rechercher avec références enrichies
        if query:
            response = collection.query.bm25(
                query=query,
                filters=combined_filter,
                limit=limit,
                return_references=get_event_references()  # ✨ Enrichissement automatique
            )
        else:
            response = collection.query.fetch_objects(
                filters=combined_filter,
                limit=limit,
                return_references=get_event_references()  # ✨ Enrichissement automatique
            )
        
        # Formater les résultats avec enrichissement automatique
        events = []
        for obj in response.objects:
            # ✨ Utilisation du helper pour enrichir avec les références
            event = enrich_event_with_references(obj)
            events.append(event)
        
        return events
    
    def get_event_by_id(self, event_id: str) -> Optional[Dict[str, Any]]:
        """Récupère un événement par son ID avec références enrichies"""
        try:
            collection = self.client.collections.get("Event")
            obj = collection.query.fetch_object_by_id(
                event_id,
                return_references=get_event_references()  # ✨ Enrichissement automatique
            )
            
            if obj:
                return enrich_event_with_references(obj)  # ✨ Utilisation du helper
            return None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération de l'événement {event_id}: {e}")
            return None
    
    def update_event(self, event_id: str, updates: Dict[str, Any]) -> bool:
        """Met à jour un événement (avec support des références cross-collection)"""
        try:
            collection = self.client.collections.get("Event")
            
            # Recalculer la durée si les dates changent
            if "start_date" in updates or "end_date" in updates:
                event = self.get_event_by_id(event_id)
                start = updates.get("start_date", event["start_date"])
                end = updates.get("end_date", event["end_date"])
                
                if isinstance(start, str):
                    start = datetime.fromisoformat(start)
                if isinstance(end, str):
                    end = datetime.fromisoformat(end)
                
                updates["duration_minutes"] = int((end - start).total_seconds() / 60)
            
            # Copier toutes les propriétés (y compris project_id, person_ids, location_id pour compatibilité)
            properties = {}
            for k, v in updates.items():
                properties[k] = v
            
            properties["updated_at"] = datetime.now(timezone.utc)
            
            # Préparer les références
            references = {}
            
            if 'project_id' in updates:
                if updates['project_id']:
                    references['project'] = updates['project_id']
                    logger.info(f"✅ Référence projet: {updates['project_id']}")
                else:
                    references['project'] = []  # Vide = suppression
            
            if 'person_ids' in updates:
                if updates['person_ids']:
                    references['participants'] = updates['person_ids']
                    logger.info(f"✅ Références participants: {len(updates['person_ids'])} personne(s)")
                else:
                    references['participants'] = []  # Vide = suppression
            
            if 'location_id' in updates:
                if updates['location_id']:
                    references['locationRef'] = updates['location_id']
                    logger.info(f"✅ Référence lieu: {updates['location_id']}")
                else:
                    references['locationRef'] = []  # Vide = suppression
            
            # Mettre à jour les propriétés
            collection.data.update(
                uuid=event_id,
                properties=properties
            )
            
            # Mettre à jour les références séparément
            if 'project_id' in updates:
                try:
                    collection.data.reference_delete(from_uuid=event_id, from_property="project")
                except:
                    pass
                
                if updates['project_id']:
                    collection.data.reference_add(
                        from_uuid=event_id,
                        from_property="project",
                        to=updates['project_id']
                    )
            
            if 'person_ids' in updates:
                try:
                    collection.data.reference_delete(from_uuid=event_id, from_property="participants")
                except:
                    pass
                
                if updates['person_ids']:
                    for person_id in updates['person_ids']:
                        collection.data.reference_add(
                            from_uuid=event_id,
                            from_property="participants",
                            to=person_id
                        )
            
            if 'location_id' in updates:
                try:
                    collection.data.reference_delete(from_uuid=event_id, from_property="locationRef")
                except:
                    pass
                
                if updates['location_id']:
                    collection.data.reference_add(
                        from_uuid=event_id,
                        from_property="locationRef",
                        to=updates['location_id']
                    )
            
            logger.info(f"✅ Événement mis à jour: {event_id}")
            return True
        except Exception as e:
            logger.error(f"❌ Erreur lors de la mise à jour de l'événement {event_id}: {e}")
            return False
    
    def delete_event(self, event_id: str) -> bool:
        """Supprime un événement"""
        try:
            collection = self.client.collections.get("Event")
            collection.data.delete_by_id(event_id)
            logger.info(f"Événement supprimé: {event_id}")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la suppression de l'événement {event_id}: {e}")
            return False
    
    def check_scheduling_conflicts(
        self,
        due_date: datetime,
        duration_minutes: int = 60,
        location_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Vérifie les conflits potentiels pour une date/heure donnée
        
        Args:
            due_date: Date et heure de la tâche
            duration_minutes: Durée estimée de la tâche en minutes
            location_id: ID du lieu (pour détecter conflits de déplacement)
        
        Returns:
            Liste des tâches en conflit potentiel
        """
        try:
            tasks = self.client.collections.get("Task")
            
            # Calculer la fenêtre de temps
            if due_date.tzinfo is None:
                due_date = due_date.replace(tzinfo=timezone.utc)
            
            from datetime import timedelta
            start_window = due_date - timedelta(minutes=duration_minutes)
            end_window = due_date + timedelta(minutes=duration_minutes)
            
            # Chercher les tâches dans cette fenêtre de temps
            response = tasks.query.fetch_objects(
                filters=(
                    Filter.by_property("due_date").greater_or_equal(start_window) &
                    Filter.by_property("due_date").less_or_equal(end_window) &
                    Filter.by_property("status").not_equal("done")
                ),
                limit=50
            )
            
            conflicts = []
            for obj in response.objects:
                task = {
                    "id": str(obj.uuid),
                    "title": obj.properties.get("title"),
                    "due_date": obj.properties.get("due_date"),
                    "location": obj.properties.get("location"),
                    "location_id": obj.properties.get("location_id"),
                    "conflict_type": "time_overlap"
                }
                
                # Détection de conflit de lieu
                if location_id and obj.properties.get("location_id"):
                    if location_id != obj.properties.get("location_id"):
                        task["conflict_type"] = "different_location"
                
                conflicts.append(task)
            
            return conflicts
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la vérification des conflits: {e}")
            return []

    
    # === MINDMAPS ===
    
    def create_mindmap(self, title: str, description: str = "", mindmap_data: Dict[str, Any] = None) -> str:
        """Crée une nouvelle mindmap"""
        import json
        if mindmap_data is None:
            mindmap_data = {"nodes": [], "links": []}
        
        mindmaps = self.client.collections.get("Mindmap")
        now = datetime.now(timezone.utc)
        
        mindmap_id = mindmaps.data.insert(
            properties={
                "title": title,
                "description": description,
                "mindmap_data": json.dumps(mindmap_data),  # Sérialiser en JSON
                "created_at": now,
                "updated_at": now
            }
        )
        
        return str(mindmap_id)
    
    def search_mindmaps(self, query: str = "", limit: int = 20) -> List[Dict[str, Any]]:
        """Recherche des mindmaps par titre ou description"""
        import json
        mindmaps = self.client.collections.get("Mindmap")
        
        if query:
            results = mindmaps.query.bm25(query=query, limit=limit)
        else:
            results = mindmaps.query.fetch_objects(limit=limit)
        
        mindmap_list = []
        for obj in results.objects:
            props = dict(obj.properties)
            # Désérialiser le JSON
            if "mindmap_data" in props and isinstance(props["mindmap_data"], str):
                props["mindmap_data"] = json.loads(props["mindmap_data"])
            mindmap_list.append({"id": str(obj.uuid), **props})
        
        return mindmap_list
    
    def get_mindmap_by_id(self, mindmap_id: str) -> Optional[Dict[str, Any]]:
        """Récupère une mindmap par son ID"""
        import json
        mindmaps = self.client.collections.get("Mindmap")
        
        try:
            obj = mindmaps.query.fetch_object_by_id(mindmap_id)
            if obj:
                props = dict(obj.properties)
                # Désérialiser le JSON
                if "mindmap_data" in props and isinstance(props["mindmap_data"], str):
                    props["mindmap_data"] = json.loads(props["mindmap_data"])
                return {"id": str(obj.uuid), **props}
        except Exception:
            pass
        
        return None
    
    def update_mindmap(self, mindmap_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Met à jour une mindmap"""
        import json
        mindmaps = self.client.collections.get("Mindmap")
        
        allowed_fields = ["title", "description", "mindmap_data"]
        filtered_updates = {k: v for k, v in updates.items() if k in allowed_fields}
        
        # Sérialiser mindmap_data si présent
        if "mindmap_data" in filtered_updates and isinstance(filtered_updates["mindmap_data"], dict):
            filtered_updates["mindmap_data"] = json.dumps(filtered_updates["mindmap_data"])
        
        filtered_updates["updated_at"] = datetime.now(timezone.utc)
        
        mindmaps.data.update(uuid=mindmap_id, properties=filtered_updates)
        
        return self.get_mindmap_by_id(mindmap_id)
    
    def delete_mindmap(self, mindmap_id: str) -> bool:
        """Supprime une mindmap"""
        mindmaps = self.client.collections.get("Mindmap")
        
        try:
            mindmaps.data.delete_by_id(mindmap_id)
            return True
        except Exception:
            return False
    
    def _ensure_schema_exists(self):
        """Initialise le schéma Weaviate si les collections n'existent pas"""
        try:
            # Vérifier et créer les collections principales
            # Ordre important : d'abord les collections de base, puis celles qui les référencent
            collections_to_create = [
                ("Project", WeaviateSchemasWithRefs.get_project_schema()),
                ("Person", WeaviateSchemasWithRefs.get_person_schema()),
                ("Location", WeaviateSchemasWithRefs.get_location_schema()),
                ("Task", WeaviateSchemasWithRefs.get_task_schema()),
                ("Event", WeaviateSchemasWithRefs.get_event_schema()),
                ("Conversation", WeaviateSchemasWithRefs.get_conversation_schema()),
                ("Mindmap", WeaviateSchemas.get_mindmap_schema())
            ]
            
            for collection_name, schema in collections_to_create:
                try:
                    # Vérifier si la collection existe
                    if self.client.collections.exists(collection_name):
                        logger.info(f"✅ Collection {collection_name} existe déjà")
                    else:
                        # Créer la collection
                        logger.info(f"🔧 Création de la collection {collection_name}...")
                        self.client.collections.create_from_dict(schema)
                        logger.info(f"✅ Collection {collection_name} créée avec succès")
                except Exception as e:
                    logger.warning(f"⚠️ Erreur lors de la création de {collection_name}: {e}")
                    # Continuer avec les autres collections
                    continue
            
            logger.info("✅ Schéma Weaviate initialisé")
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de l'initialisation du schéma: {e}")
            # Ne pas faire échouer la connexion pour autant
