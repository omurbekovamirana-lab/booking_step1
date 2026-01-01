from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Optional
from datetime import datetime
import uuid


@dataclass
class Person:
    """Человек — владелец брони."""
    id: str
    name: str
    email: str

    def __repr__(self) -> str:
        return f"Person(id={self.id!r}, name={self.name!r})"


@dataclass
class Seat:
    """Место в самолёте."""
    seat_id: str
    is_available: bool = True

    def reserve(self) -> None:
        if not self.is_available:
            raise ValueError(f"Seat {self.seat_id} is already reserved.")
        self.is_available = False

    def release(self) -> None:
        self.is_available = True


@dataclass
class Reservation:
    """Бронирование — привязано к рейсу, месту и человеку."""
    id: str
    flight_id: str
    seat_id: str
    person: Person
    created_at: datetime = field(default_factory=datetime.utcnow)
    price: Optional[float] = None

    def __repr__(self) -> str:
        return (f"Reservation(id={self.id!r}, flight_id={self.flight_id!r}, "
                f"seat_id={self.seat_id!r}, person={self.person.name!r})")


class Flight:
    """Рейс — содержит карту мест и операции с бронированием."""
    def __init__(self, id: str, origin: str, destination: str, departure_time: datetime, seat_ids: list[str]):
        self.id = id
        self.origin = origin
        self.destination = destination
        self.departure_time = departure_time
        # seat_map: seat_id -> Seat
        self.seat_map: Dict[str, Seat] = {s: Seat(s, True) for s in seat_ids}
        # reservations: reservation_id -> Reservation
        self.reservations: Dict[str, Reservation] = {}

    def has_free_seat(self) -> bool:
        return any(seat.is_available for seat in self.seat_map.values())

    def get_available_seats(self) -> list[str]:
        return [sid for sid, seat in self.seat_map.items() if seat.is_available]

    def allocate_seat(self, seat_id: Optional[str] = None) -> str:
        """Резервирует конкретное место или первое доступное. Возвращает seat_id."""
        if seat_id:
            seat = self.seat_map.get(seat_id)
            if seat is None:
                raise ValueError(f"Seat {seat_id} does not exist.")
            if not seat.is_available:
                raise ValueError(f"Seat {seat_id} already reserved.")
            seat.reserve()
            return seat_id

        # найти первое доступное
        for sid, seat in self.seat_map.items():
            if seat.is_available:
                seat.reserve()
                return sid
        raise ValueError("No available seats")

    def reserve_seat(self, person: Person, seat_id: Optional[str] = None, price: Optional[float] = None) -> Reservation:
        """Создать бронирование (Reservation)."""
        allocated = self.allocate_seat(seat_id)
        res_id = str(uuid.uuid4())
        reservation = Reservation(id=res_id, flight_id=self.id, seat_id=allocated, person=person, price=price)
        self.reservations[res_id] = reservation
        return reservation

    def change_flight(self, reservation_id: str, new_flight: Flight) -> bool:
        """
        Перенести бронирование на новый рейс.
        Простая логика: если в новом рейсе есть свободное место — переносим.
        Возвращает True при успехе.
        """
        res = self.reservations.get(reservation_id)
        if res is None:
            raise ValueError("Reservation not found in this flight.")

        # Проверяем места в новом рейсе
        if not new_flight.has_free_seat():
            return False

        # освобождаем старое место
        old_seat = self.seat_map.get(res.seat_id)
        if old_seat:
            old_seat.release()

        # резервируем место в новом рейсе (попробуем сохранить тот же seat_id, иначе любое)
        try:
            new_seat_id = new_flight.allocate_seat(res.seat_id)
        except ValueError:
            new_seat_id = new_flight.allocate_seat()  # любое доступное

        # удалить из старого рейса
        del self.reservations[reservation_id]

        # обновить данные брони и добавить в новый рейс
        res.flight_id = new_flight.id
        res.seat_id = new_seat_id
        new_flight.reservations[reservation_id] = res
        return True
