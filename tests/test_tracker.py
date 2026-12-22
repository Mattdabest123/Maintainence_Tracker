"""Tests for the plain data functions in tracker.py."""

import tracker


def test_load_requests_returns_empty_list_when_file_is_missing(temp_data_file):
    assert tracker.load_requests() == []


def test_save_then_load_round_trips_the_same_data(temp_data_file):
    requests = [
        {"id": 1, "unit": "101", "description": "Leak", "priority": "High", "done": False}
    ]
    tracker.save_requests(requests)
    assert tracker.load_requests() == requests


def test_next_id_on_empty_list_is_one():
    assert tracker.next_id([]) == 1


def test_next_id_is_one_more_than_the_highest_existing_id():
    requests = [{"id": 3}, {"id": 7}, {"id": 2}]
    assert tracker.next_id(requests) == 8
