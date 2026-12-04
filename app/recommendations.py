from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class SupplyItem(BaseModel):
    product_id: str = Field(min_length=1, alias="productId")
    location_id: str = Field(min_length=1, alias="locationId")
    current_stock: float = Field(ge=0, alias="currentStock")
    demand_window: float = Field(ge=0, alias="demandWindow")
    lead_time_days: float = Field(ge=0, alias="leadTimeDays")


class RecommendationRequest(BaseModel):
    reference_date: date = Field(alias="referenceDate")
    items: list[SupplyItem]


class Recommendation(BaseModel):
    product_id: str = Field(alias="productId")
    location_id: str = Field(alias="locationId")
    action: Literal["REVIEW"]
    explanation: str


class RecommendationResponse(BaseModel):
    recommendations: list[Recommendation]
