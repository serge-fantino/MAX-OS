"""
Validateurs pour les données de l'application
"""
from typing import Optional
from pydantic import BaseModel, Field, field_validator
from datetime import datetime


class TaskInput(BaseModel):
    """Modèle de validation pour la création d'une tâche"""
    
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = Field(None, max_length=5000)
    due_date: Optional[datetime] = None
    priority: str = Field(default="normal")
    status: str = Field(default="todo")
    tags: list[str] = Field(default_factory=list)
    context: Optional[str] = Field(None, max_length=200)
    is_recurring: bool = False
    recurrence_rule: Optional[str] = None
    
    @field_validator("priority")
    @classmethod
    def validate_priority(cls, v: str) -> str:
        """Valide que la priorité est valide"""
        valid_priorities = ["low", "normal", "high", "urgent"]
        if v not in valid_priorities:
            raise ValueError(f"Priorité doit être parmi: {', '.join(valid_priorities)}")
        return v
    
    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        """Valide que le statut est valide"""
        valid_statuses = ["todo", "in_progress", "done"]
        if v not in valid_statuses:
            raise ValueError(f"Statut doit être parmi: {', '.join(valid_statuses)}")
        return v
    
    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v: list[str]) -> list[str]:
        """Valide les tags"""
        if len(v) > 20:
            raise ValueError("Maximum 20 tags par tâche")
        return [tag.strip().lower() for tag in v if tag.strip()]


class TaskUpdate(BaseModel):
    """Modèle de validation pour la mise à jour d'une tâche"""
    
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    description: Optional[str] = Field(None, max_length=5000)
    due_date: Optional[datetime] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    tags: Optional[list[str]] = None
    context: Optional[str] = Field(None, max_length=200)
    is_recurring: Optional[bool] = None
    recurrence_rule: Optional[str] = None
    project_id: Optional[str] = None
    person_ids: Optional[list[str]] = None
    location: Optional[str] = None
    location_id: Optional[str] = None
    
    @field_validator("priority")
    @classmethod
    def validate_priority(cls, v: Optional[str]) -> Optional[str]:
        """Valide que la priorité est valide"""
        if v is None:
            return v
        valid_priorities = ["low", "normal", "high", "urgent"]
        if v not in valid_priorities:
            raise ValueError(f"Priorité doit être parmi: {', '.join(valid_priorities)}")
        return v
    
    @field_validator("status")
    @classmethod
    def validate_status(cls, v: Optional[str]) -> Optional[str]:
        """Valide que le statut est valide"""
        if v is None:
            return v
        valid_statuses = ["todo", "in_progress", "done"]
        if v not in valid_statuses:
            raise ValueError(f"Statut doit être parmi: {', '.join(valid_statuses)}")
        return v
    
    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v: Optional[list[str]]) -> Optional[list[str]]:
        """Valide les tags"""
        if v is None:
            return v
        if len(v) > 20:
            raise ValueError("Maximum 20 tags par tâche")
        return [tag.strip().lower() for tag in v if tag.strip()]


class SearchFilters(BaseModel):
    """Modèle de validation pour les filtres de recherche"""
    
    query: Optional[str] = None
    status: Optional[str] = "all"
    priority: Optional[str] = None
    context: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    date_start: Optional[datetime] = None
    date_end: Optional[datetime] = None
    limit: int = Field(default=20, ge=1, le=100)
    
    @field_validator("status")
    @classmethod
    def validate_status(cls, v: Optional[str]) -> Optional[str]:
        """Valide que le statut est valide"""
        if v is None or v == "all":
            return v
        valid_statuses = ["todo", "in_progress", "done", "all"]
        if v not in valid_statuses:
            raise ValueError(f"Statut doit être parmi: {', '.join(valid_statuses)}")
        return v

