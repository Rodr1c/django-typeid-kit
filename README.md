# django-typeid-kit

Reusable TypeID utilities for Django models.

## What you get

- `TypeIDField`: a `CharField` that auto-generates UUIDv7-based TypeIDs.
- `AbstractTypeIDModel`: an abstract base model with a TypeID primary key,
  `created_at` / `updated_at` timestamps, and prefix enforcement.

## Installation

Add the package (e.g. from Git):

```bash
uv add git+https://github.com/kreativedev/django-typeid-kit.git
```

Then add the app to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    "django_typeid_kit",
]
```

## Abstract model behavior

`AbstractTypeIDModel` provides:

- `id`: a `TypeIDField` primary key.
- `TYPEID_PREFIX`: class attribute used to prefix TypeIDs.
- `created_at` / `updated_at`: timestamp fields with indexes.
- Validation in `clean()` that enforces the `{prefix}_` prefix.
- Convenience properties:
  - `typeid`: string form of the TypeID.
  - `base_uuid`: UUID extracted from the TypeID.

### How prefix binding works

`TypeIDField` can use a static prefix or pull it from the model class:

- If you pass `prefix="foo"`, the field always uses `foo`.
- If you pass `prefix=None` (the default in `AbstractTypeIDModel`), the field
  binds the prefix from `TYPEID_PREFIX` when the *concrete* model class is
  constructed.

That means subclasses only need to set `TYPEID_PREFIX`.

### Example

```python
from django.db import models
from django_typeid_kit.models import AbstractTypeIDModel

class Customer(AbstractTypeIDModel):
    TYPEID_PREFIX = "cus"
    name = models.CharField(max_length=200)

class Invoice(AbstractTypeIDModel):
    TYPEID_PREFIX = "inv"
    total_cents = models.PositiveIntegerField()
```

Creating records will generate IDs like `cus_01h...` and `inv_01h...`.

### Validation

If you manually set `id`, `clean()` will enforce the prefix:

```python
customer.id = "inv_01h..."  # raises ValidationError for Customer
customer.full_clean()
```

## Using TypeIDField directly

```python
from django.db import models
from django_typeid_kit.fields import TypeIDField

class ExternalThing(models.Model):
    id = TypeIDField(primary_key=True, prefix="ext")
```

## Notes

- `TypeIDField` defaults to `editable=False` and computes `max_length` based on
  the prefix length.
- `AbstractTypeIDModel` is abstract by design; always subclass it.
