from dataclasses import dataclass
from uuid import uuid4


@dataclass(frozen=True)
class Product:
    name: str
    description: str
    price: float
    category: str
    stock: int

    @property
    def display_price(self) -> str:
        """Price as the dashboard renders it, e.g. '$349.99' / '$-10.00'."""
        return f"${self.price:.2f}"

    @classmethod
    def unique(cls, **overrides) -> "Product":
        """A valid product with a unique name, so a test can never match a
        pre-existing card by accident. Pass overrides for defect scenarios
        (e.g. price=-10)."""
        defaults = {
            "name": f"4K Monitor {uuid4().hex[:6]}",
            "description": "27-inch 4K UHD monitor with HDR",
            "price": 349.99,
            "category": "Electronics",
            "stock": 12,
        }
        defaults.update(overrides)
        return cls(**defaults)
