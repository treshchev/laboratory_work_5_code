"""Интеграционный тест book_room на реальной базе."""

from datetime import datetime

import pytest

from app.models import Booking, Room
from app.repositories import BookingRepository, RoomRepository
from app.service import book_room


@pytest.mark.integration
def test_book_room_saves_booking(db_session):
    room = Room(name="Тестовая", capacity=4)
    db_session.add(room)
    db_session.flush()  # чтобы база выдала room.id

    start = datetime(2026, 1, 1, 10, 0)
    end = datetime(2026, 1, 1, 11, 0)
    booking = book_room(
        room.id,
        "Анна",
        start,
        end,
        RoomRepository(db_session),
        BookingRepository(db_session),
    )

    # выбираем колонки, а не объект, чтобы прочитать строку из таблицы
    row = (
        db_session.query(Booking.room_id, Booking.start_time, Booking.end_time)
        .filter(Booking.id == booking.id)
        .one()
    )
    assert row.room_id == room.id
    assert row.start_time == start
    assert row.end_time == end
