# Encoding: utf8

import pytest
parametrize = pytest.mark.parametrize

from sqlalchemy.engine.url import make_url

import pokedex.db
from pokedex.db import metadata


@parametrize(('uri', 'expected'), [
    ('mysql://host/db', 'mysql://host/db?charset=utf8'),
    ('mysql://host/db?ssl=true', 'mysql://host/db?ssl=true&charset=utf8'),
    ('postgresql://host/db?a=1&b=2', 'postgresql://host/db?a=1&b=2&charset=utf8'),
])
def test_add_query_param(uri, expected):
    assert pokedex.db._add_query_param(uri, 'charset', 'utf8') == expected


@pytest.fixture
def restore_metadata_bind():
    # connect() rebinds the shared metadata; put it back for other tests
    old_bind = metadata.bind
    yield
    metadata.bind = old_bind


def test_connect_leaves_arguments_alone(restore_metadata_bind):
    engine_args = {'url': 'sqlite://'}
    session_args = {}
    pokedex.db.connect(engine_args=engine_args, session_args=session_args)
    assert engine_args == {'url': 'sqlite://'}
    assert session_args == {}


def test_connect_does_not_remember_previous_uri(restore_metadata_bind):
    # A URI passed to one call used to be written into the shared default
    # engine_args dict, so the next call without a URI silently reused it.
    pokedex.db.connect('sqlite://')
    for default in pokedex.db.connect.__defaults__:
        assert not default


def test_safe_url_string_hides_password():
    url = make_url('postgresql://pokeuser:hunter2@dbhost/pokedex')
    shown = pokedex.db.safe_url_string(url)
    assert 'hunter2' not in shown
    assert 'pokeuser' in shown
    assert 'dbhost' in shown
