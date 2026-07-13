from fastapi import FastAPI, Query, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

app = FastAPI()

carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]
class CarrierCreate(BaseModel):
    code: str
    name: str = Field(..., min_length= 3)
    max_weight_capacity: int = Field(gt=0)
    status: Literal["ACTIVE", "INACTIVE", "SUSPENDED"]

class ShipmentCreate(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int
    dispatch_date: str
    shift: Literal["MORNING", "AFTERNOON", "NIGHT"]

class CarrierUpdate(BaseModel):
    code: str
    name: str = Field(min_length=3)
    max_weight_capacity: int = Field(gt=0)
    status: Literal["ACTIVE", "INACTIVE", "SUSPENDED"]

@app.post("/carriers")
def add_carriers(create_carrier: CarrierCreate):
    for carrier in carriers:
        if carrier["code"] == create_carrier.code:
            return {
                "message": "Mã đơn vị đã tồn tại",
                "data": None
            }
    if carriers:
        new_id = max(carrier["id"] for carrier in carriers) + 1
    else:
        new_id = 1
    add_new_carrier ={
        "id": new_id,
        "code": create_carrier.code,
        "name": create_carrier.name,
        "max_weight_capacity": create_carrier.max_weight_capacity,
        "status": create_carrier.status
    }
    carriers.append(add_new_carrier)
    return{
        "message": "Thêm đối tác thành công",
        "data": carriers
    }

@app.get("/carriers")
def get_carriers(
    keyword: str = Query(default=None),
    status: str = Query(default=None),
    min_weight: int = Query(default=None)
):

    result = carriers

    if keyword:
        result = [
            carrier
            for carrier in result
            if keyword.lower() in carrier["code"].lower()
            or keyword.lower() in carrier["name"].lower()
        ]

    if status:
        result = [
            carrier
            for carrier in result
            if carrier["status"] == status
        ]

    if min_weight:
        result = [
            carrier
            for carrier in result
            if carrier["max_weight_capacity"] >= min_weight
        ]

    return result

@app.get("/carriers/{carrier_id}")
def get_carrier(carrier_id: int):

    for carrier in carriers:
        if carrier["id"] == carrier_id:
            return carrier

    raise HTTPException(
        status_code=404,
        detail="Carrier not found"
    )

@app.put("/carriers/{carrier_id}")
def update_carrier(
    carrier_id: int,
    updated_carrier: CarrierUpdate
):

    carrier = None

    for item in carriers:
        if item["id"] == carrier_id:
            carrier = item
            break

    if carrier is None:
        raise HTTPException(
            status_code=404,
            detail="Carrier not found"
        )

    for item in carriers:
        if (
            item["code"] == updated_carrier.code
            and item["id"] != carrier_id
        ):
            raise HTTPException(
                status_code=400,
                detail="Carrier code already exists"
            )

    carrier["code"] = updated_carrier.code
    carrier["name"] = updated_carrier.name
    carrier["max_weight_capacity"] = updated_carrier.max_weight_capacity
    carrier["status"] = updated_carrier.status

    return {
        "message": "Carrier updated successfully",
        "data": carrier
    }

@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id: int):

    for index, carrier in enumerate(carriers):

        if carrier["id"] == carrier_id:

            deleted_carrier = carriers.pop(index)

            return {
                "message": "Carrier deleted successfully",
                "data": deleted_carrier
            }
    raise HTTPException(
        status_code=404,
        detail="Carrier not found"
    )

@app.post("/shipments")
def add_shipment(new_shipment: ShipmentCreate):

    carrier = None

    for item in carriers:
        if item["id"] == new_shipment.carrier_id:
            carrier = item
            break

    if carrier is None:
        raise HTTPException(
            status_code=404,
            detail="Carrier not found"
        )

    if carrier["status"] != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Carrier is not active"
        )

    if new_shipment.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(
            status_code=400,
            detail="Shipment exceeds carrier capacity"
        )

    for shipment in shipments:
        if (
            shipment["carrier_id"] == new_shipment.carrier_id
            and shipment["dispatch_date"] == new_shipment.dispatch_date
            and shipment["shift"] == new_shipment.shift
        ):
            raise HTTPException(
                status_code=400,
                detail="Carrier already has a shipment in this shift"
            )

    new_id = max(
        [shipment["id"] for shipment in shipments],
        default=0
    ) + 1

    shipment = {
        "id": new_id,
        "carrier_id": new_shipment.carrier_id,
        "order_reference": new_shipment.order_reference,
        "total_weight": new_shipment.total_weight,
        "dispatch_date": new_shipment.dispatch_date,
        "shift": new_shipment.shift
    }

    shipments.append(shipment)

    return {
        "message": "Shipment created successfully",
        "data": shipment
    }

@app.get("/shipments")
def get_shipments():

    return {
        "message": "Shipment list retrieved successfully",
        "total": len(shipments),
        "data": shipments
    }