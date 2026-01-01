from models import Person, Flight
from datetime import datetime

p = Person(id="u1", name="Mirana", email="mirana@example.com")
flight = Flight(id="f100", origin="OSH", destination="BISH", departure_time=datetime(2025,6,1,12,0), seat_ids=["1A","1B","1C"])
res = flight.reserve_seat(person=p, seat_id="1A", price=50.0)
print("Reservation created:", res)
print("Available seats now:", flight.get_available_seats())
