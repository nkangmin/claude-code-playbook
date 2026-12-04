"""Stock levels per SKU. SKUs are case-insensitive and stored upper-case."""


class OutOfStock(Exception):
    pass


class Inventory:
    def __init__(self):
        self._stock = {}
        self.log = []  # (action, sku, quantity) for every change that happened

    def add(self, sku, quantity):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        sku = sku.upper()
        self._stock[sku] = self._stock.get(sku, 0) + quantity
        self.log.append(("add", sku, quantity))

    def remove(self, sku, quantity):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        sku = sku.upper()
        if self._stock.get(sku, 0) < quantity:
            raise OutOfStock(sku)
        self._stock[sku] -= quantity
        self.log.append(("remove", sku, quantity))

    def level(self, sku):
        return self._stock.get(sku.upper(), 0)

    def reserve(self, order):
        """Remove every (sku, quantity) in order."""
        for sku, quantity in order:
            self.remove(sku, quantity)
