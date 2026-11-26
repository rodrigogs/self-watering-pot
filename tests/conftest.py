import pytest


@pytest.fixture(scope="session")
def pot():
    import pot as pot_mod
    return pot_mod.make_pot()


@pytest.fixture(scope="session")
def saucer():
    import saucer as saucer_mod
    return saucer_mod.make_saucer()
