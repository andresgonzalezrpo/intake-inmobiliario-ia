from pydantic import BaseModel


class IntakeParsedProperty(BaseModel):
    neighborhood_id: int | None = None
    property_type_id: int | None = None
    price: float | None = None
    built_area: float | None = None
    bedrooms: int | None = None
    bathrooms: float | None = None
    parking_spaces: float | None = None
    floor_level: int | None = None
    built_year: int | None = None
    estrato: int | None = None
    storage_room: bool | None = None
    has_elevator: bool | None = None
    hoa_fee: float | None = None
    property_tax: float | None = None
    link: str | None = None
    commission_rate: float | None = None
    payment_method_id: int | None = None
    raw_payload: str | None = None


class IntakeParsedBuyerRequest(BaseModel):
    property_type_ids: list[int] | None = None
    neighborhood_ids: list[int] | None = None
    comuna_ids: list[int] | None = None
    city_ids: list[int] | None = None
    budget: float | None = None
    min_bedrooms: int | None = None
    min_bathrooms: int | None = None
    min_parking_spaces: float | None = None
    storage_room: bool | None = None
    has_elevator: bool | None = None
    payment_method_id: int | None = None
    own_resources_amount: float | None = None
    raw_payload: str | None = None
