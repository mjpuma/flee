import math

import pytest

from flee import flee, moving
from flee.SimulationSettings import SimulationSettings as settings


@pytest.fixture
def town(tmp_path, monkeypatch):
    # YAML loading changes process-wide settings. Restore the state after each case.
    for name, value in vars(settings).items():
        if isinstance(value, dict):
            monkeypatch.setattr(settings, name, value.copy())
    config = tmp_path / "movement.yml"
    config.write_text("move_rules:\n  decision_mode: blend\n  enable_panic_clamp: false\n"
                      "  s1s2_model_params: {alpha: 1, beta: 1, kappa: 2}\n")
    settings.ReadFromYML(str(config))
    e = flee.Ecosystem()
    a = e.addLocation(name="A", movechance=0.2)
    b = e.addLocation(name="B", movechance=0.2)
    e.linkUp(endpoint1="A", endpoint2="B", distance=2.0)
    a.conflict = .8
    b.conflict = .1
    e.addAgent(location=a, attributes={"experience_index": .5})
    return e.agents[0]


def test_configured_blend_and_reload(town):
    p, provisional = moving.calculateMoveChance(town, False, 0)
    weight = (1 - .9 * math.exp(-.5)) * math.exp(-.8)
    assert p == pytest.approx((1 - weight) * .2 + weight / (1 + math.exp(-.7)))
    assert provisional is False
    assert "_temp_route" not in town.attributes
    settings.ReadFromYML("empty.yml")
    assert moving.calculateMoveChance(town, False, 0) == (.2, False)


@pytest.mark.parametrize("flag", ["camp", "idpcamp"])
def test_preserves_camp_probability(town, flag):
    setattr(town.location, flag, True)
    assert moving.calculateMoveChance(town, False, 0) == (.2, False)


def test_closed_link_and_forced_moves(town):
    town.location.links[0].closed = True
    assert moving.calculateMoveChance(town, False, 0) == (.2, False)
    town.location.links[0].closed = False
    town.location.town = True
    assert moving.calculateMoveChance(town, True, 0) == (1., False)
    town.route = ["B"]
    assert moving.calculateMoveChance(town, False, 0) == (1., False)


def test_incompatible_options(town, tmp_path):
    config = tmp_path / "invalid.yml"
    config.write_text("move_rules:\n  decision_mode: switch\n  two_system_decision_making: true\n")
    with pytest.raises(ValueError, match="Choose either"):
        settings.ReadFromYML(str(config))


@pytest.mark.parametrize("mode, expected", [("switch", .5), ("sys1_only", .2)])
def test_missing_experience_and_equal_threat(town, tmp_path, mode, expected):
    config = tmp_path / "mode.yml"
    config.write_text(f"move_rules:\n  decision_mode: {mode}\n"
                      "  s1s2_model_params: {switch_threshold: 0}\n")
    settings.ReadFromYML(str(config))
    town.attributes.pop("experience_index")
    town.location.conflict = 0
    town.location.links[0].endpoint.conflict = 0
    assert moving.calculateMoveChance(town, False, 0) == (expected, False)
