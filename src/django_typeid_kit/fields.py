# src/django_typeid_kit/fields.py
from django.db import models
from typeid import TypeID


class TypeIDField(models.CharField):
    """
    CharField that generates TypeIDs.

    Behavior:
    - If prefix is provided explicitly, use it.
    - If prefix is None, pull prefix from model.TYPEID_PREFIX
      at class construction time (contribute_to_class).
    - Computes max_length automatically unless user sets max_length.
    - Non-editable by default.
    """

    description = "TypeID (UUIDv7-based) string field"

    def __init__(self, *args, prefix=None, **kwargs):
        # prefix=None means "use model's TYPEID_PREFIX"
        self.prefix = prefix  # may be None until contribute_to_class

        # Track whether max_length was supplied by user.
        self._user_max_length = "max_length" in kwargs

        # If prefix is a concrete string now, compute max_length now.
        if prefix:
            computed_max_len = len(prefix) + 1 + 26
            kwargs.setdefault("max_length", computed_max_len)
        else:
            # No prefix known yet (or empty). Default to bare TypeID length.
            kwargs.setdefault("max_length", 26)

        kwargs.setdefault("editable", False)
        super().__init__(*args, **kwargs)

    def contribute_to_class(self, cls, name, private_only=False, **kwargs):
        """
        Bind prefix at concrete model construction time.
        For abstract models, leave prefix=None so children can bind.
        """
        if self.prefix is None:
            if getattr(cls._meta, "abstract", False):
                # Abstract base: don't bind prefix yet.
                # Keep default max_length unless user explicitly set it.
                if not self._user_max_length:
                    self.max_length = 26
            else:
                # Concrete child: bind from TYPEID_PREFIX.
                model_prefix = getattr(cls, "TYPEID_PREFIX", "") or ""
                self.prefix = model_prefix

                if not self._user_max_length:
                    self.max_length = (len(self.prefix) + 1 + 26) if self.prefix else 26

        super().contribute_to_class(cls, name, private_only=private_only, **kwargs)

    def deconstruct(self):
        name, path, args, kwargs = super().deconstruct()
        kwargs["prefix"] = self.prefix
        if self._user_max_length:
            kwargs["max_length"] = self.max_length
        return name, path, args, kwargs

    def generate(self, model_instance=None) -> str:
        """
        Generate a TypeID string. If for some reason prefix wasn't bound,
        fall back to instance.TYPEID_PREFIX.
        """
        prefix = self.prefix
        if prefix is None and model_instance is not None:
            prefix = getattr(model_instance, "TYPEID_PREFIX", "") or ""

        return str(TypeID(prefix=prefix)) if prefix else str(TypeID())

    def pre_save(self, model_instance, add):
        value = getattr(model_instance, self.attname)
        if add and not value:
            value = self.generate(model_instance=model_instance)
            setattr(model_instance, self.attname, value)
        return value
