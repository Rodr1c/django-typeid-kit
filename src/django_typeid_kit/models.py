# src/django_typeid_kit/models.py
from django.core.exceptions import ValidationError
from django.db import models
from typeid import TypeID
from .fields import TypeIDField


class AbstractTypeIDModel(models.Model):
    """
    Abstract base model:
    - TypeID string primary key
    - created_at / updated_at
    - prefix enforcement via TYPEID_PREFIX

    Subclasses only override TYPEID_PREFIX.
    """

    TYPEID_PREFIX = "obj"  # override per concrete model

    id = TypeIDField(primary_key=True, prefix=None)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, db_index=True)

    class Meta:
        abstract = True
        ordering = ("-created_at",)

    def clean(self):
        super().clean()
        prefix = getattr(self, "TYPEID_PREFIX", "")
        if prefix and self.id and not str(self.id).startswith(prefix + "_"):
            raise ValidationError(
                {"id": f"ID must start with '{prefix}_' (got '{self.id}')."}
            )

    @property
    def typeid(self) -> str:
        return str(self.id)

    @property
    def base_uuid(self):
        return TypeID.from_string(str(self.id)).uuid
