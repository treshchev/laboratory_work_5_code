"""Доменные тесты book_room."""

from datetime import datetime

import pytest

from app.models import Booking
from app.service import book_room


def at(hour, minute=0):
    return datetime(2026, 1, 1, hour, minute)


def add_existing_booking(fake_bookings):
    booking = Booking(room_id=1, organizer="Анна", start_time=at(10), end_time=at(11))
    fake_bookings.add(booking)


@pytest.mark.unit
def test_book_room_success(fake_rooms, fake_bookings):
    booking = book_room(1, "Борис", at(10), at(11), fake_rooms, fake_bookings)

    assert fake_bookings.added == [booking]
    assert booking.room_id == 1
    assert booking.organizer == "Борис"
    assert booking.start_time == at(10)
    assert booking.end_time == at(11)


@pytest.mark.unit
def test_book_room_unknown_room(fake_rooms, fake_bookings):
    add_existing_booking(fake_bookings)
    before = list(fake_bookings.added)

    with pytest.raises(LookupError):
        book_room(999, "Борис", at(12), at(13), fake_rooms, fake_bookings)

    assert fake_bookings.added == before


@pytest.mark.unit
@pytest.mark.parametrize(
    "start, end",
    [
        (at(13), at(12)),  # начало позже конца
        (at(12), at(12)),  # начало равно концу
    ],
)
def test_book_room_start_not_before_end(fake_rooms, fake_bookings, start, end):
    add_existing_booking(fake_bookings)
    before = list(fake_bookings.added)

    with pytest.raises(ValueError, match="Время начала"):
        book_room(1, "Борис", start, end, fake_rooms, fake_bookings)

    assert fake_bookings.added == before


# В комнате уже есть бронирование на 10:00-11:00
@pytest.mark.unit
@pytest.mark.parametrize(
    "start, end, is_free",
    [
        (at(9), at(10), True),  # заканчивается ровно в начале существующего
        (at(11), at(12), True),  # начинается ровно в конце существующего
        (at(10, 30), at(11, 30), False),  # пересекает конец
        (at(9, 30), at(10, 30), False),  # пересекает начало
        (at(10), at(11), False),  # совпадает полностью
        (at(9), at(12), False),  # полностью покрывает
        (at(10, 15), at(10, 45), False),  # полностью внутри
        # добавлено самостоятельно
        (at(9), at(10, 1), False),  # заходит на одну минуту в начало
        (at(10, 59), at(12), False),  # заходит на одну минуту в конец
        (at(10), at(10, 30), False),  # общее начало, заканчивается раньше
        (at(10, 30), at(11), False),  # общий конец, начинается позже
    ],
)
def test_book_room_overlap_borders(fake_rooms, fake_bookings, start, end, is_free):
    add_existing_booking(fake_bookings)
    before = list(fake_bookings.added)

    if is_free:
        booking = book_room(1, "Борис", start, end, fake_rooms, fake_bookings)
        assert fake_bookings.added == before + [booking]
    else:
        with pytest.raises(ValueError, match="уже забронирована"):
            book_room(1, "Борис", start, end, fake_rooms, fake_bookings)
        assert fake_bookings.added == before
