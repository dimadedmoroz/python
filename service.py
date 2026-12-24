class BusinessError(Exception):
    def __init__(self, status_code: int, code: str) -> None:
        self.status_code = status_code
        self.code = code


class StockService:
    def __init__(self, stock: dict[str, int]) -> None:
        self._available: dict[str, int] = dict(stock)
        self._active: dict[str, tuple[str, int]] = {}
        self._used_ids: set[str] = set()

    def reserve(self, res_id: str, sku: str, quantity: int) -> dict[str, str]:
        if res_id in self._used_ids:
            raise BusinessError(409, "duplicate_id")
        if sku not in self._available:
            raise BusinessError(404, "unknown_sku")
        if quantity < 1:
            raise BusinessError(422, "invalid_quantity")
        if self._available[sku] < quantity:
            raise BusinessError(409, "insufficient_stock")

        self._available[sku] -= quantity
        self._active[res_id] = (sku, quantity)
        self._used_ids.add(res_id)
        return {"id": res_id}

    def cancel(self, res_id: str) -> None:
        if res_id not in self._active:
            raise BusinessError(404, "not_active")
        sku, quantity = self._active.pop(res_id)
        self._available[sku] += quantity

    def get_state(self) -> dict:
        return {
            "available": dict(self._available),
            "active_ids": sorted(self._active.keys()),
        }