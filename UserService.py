from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from models import ParkingSlotModel, ParkingSlotCreate

class UserService:
    @staticmethod
    def create_parking_slot(db: Session, slot: ParkingSlotCreate):
        if slot.slot_code.strip() == "":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Slot code is required"
            )

        if slot.zone_name.strip() == "":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Zone name is required"
            )

        if slot.max_weight <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Max weight must be greater than 0"
            )

        existing_slot = db.query(ParkingSlotModel).filter(
            ParkingSlotModel.slot_code == slot.slot_code
        ).first()

        if existing_slot is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Slot code already exists"
            )

        new_slot = ParkingSlotModel(
            slot_code=slot.slot_code,
            zone_name=slot.zone_name,
            max_weight=slot.max_weight,
            is_available=slot.is_available
        )

        try:
            db.add(new_slot)
            db.commit()
            db.refresh(new_slot)
            return new_slot
        except SQLAlchemyError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot create parking slot"
            )

    @staticmethod
    def get_all_parking_slots(db: Session):
        return db.query(ParkingSlotModel).all()

    @staticmethod
    def get_parking_slot_by_id(db: Session, slot_id: int):
        slot = db.query(ParkingSlotModel).filter(
            ParkingSlotModel.id == slot_id
        ).first()

        if slot is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Parking slot not found"
            )

        return slot
