"""The Python constants must equal koshava/contract/enums.json, the single source of truth."""

import json
from pathlib import Path

import pytest

from koshava import constants

CONTRACT = json.loads((Path(__file__).parents[2] / "contract" / "enums.json").read_text())


def test_every_enum_matches_the_contract():
    assert set(constants.ENUMS) == set(CONTRACT["enums"])
    for name, enum in constants.ENUMS.items():
        assert {m.name: m.value for m in enum} == CONTRACT["enums"][name], name


@pytest.mark.parametrize("name", sorted(CONTRACT["constants"]))
def test_every_constant_matches_the_contract(name):
    assert getattr(constants, name) == CONTRACT["constants"][name]


def test_derived_values_follow_the_constants():
    assert constants.SESSION_IDLE.days == constants.SESSION_IDLE_DAYS
    assert constants.SESSION_RENEW.total_seconds() == constants.SESSION_RENEW_HOURS * 3600
    assert constants.OPENS.isoformat(timespec="minutes") == constants.MARKET_OPEN
    assert constants.CLOSES.isoformat(timespec="minutes") == constants.MARKET_CLOSE
    assert str(constants.IST) == constants.TIMEZONE


def test_enum_values_are_unique_within_each_enum():
    for enum in constants.ENUMS.values():
        values = [m.value for m in enum]
        assert len(values) == len(set(values))
