import sys
import json
import os
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from service import BusinessError, StockService


class ReservationRequest(BaseModel):
    id: str = Field(pattern=r"^[A-Za-z0-9_-]+$")
    sku: str
    quantity: int


def load_stock(path: str) -> dict[str, int]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return raw["stock"]


def create_app(config_path: str | None = None) -> FastAPI:
    path = config_path or os.environ.get("APP_CONFIG", "examples/config.json")
    service = StockService(load_stock(path))
    application = FastAPI()

    @application.exception_handler(BusinessError)
    async def business_error_handler(
        request: Request, exc: BusinessError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.code},
        )

    @application.post("/reservations", status_code=201)
    def create_reservation(payload: ReservationRequest) -> dict[str, str]:
        return service.reserve(payload.id, payload.sku, payload.quantity)

    @application.delete("/reservations/{res_id}", status_code=204)
    def delete_reservation(res_id: str) -> Response:
        service.cancel(res_id)
        return Response(status_code=204)

    @application.get("/state")
    def get_state() -> dict:
        return service.get_state()

    return application


app = create_app()