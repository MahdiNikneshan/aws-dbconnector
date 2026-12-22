import pytest

import connect_and_query as app

ENV = {"DB_HOST": "db.example", "DB_NAME": "app", "DB_USER": "reader", "DB_PASSWORD": "not-a-real-one"}


def test_defaults_are_secure():
    settings = app.connection_settings(ENV)
    assert settings["port"] == 5432
    assert settings["sslmode"] == "verify-full"
    assert "sslrootcert" not in settings


def test_optional_settings_are_used():
    env = ENV | {"DB_PORT": "6432", "DB_SSLMODE": "disable", "DB_SSLROOTCERT": "ca.pem"}
    settings = app.connection_settings(env)
    assert (settings["port"], settings["sslmode"], settings["sslrootcert"]) == (6432, "disable", "ca.pem")


@pytest.mark.parametrize("name", app.REQUIRED)
def test_missing_or_empty_setting_is_named(name):
    with pytest.raises(app.ConfigError, match=name):
        app.connection_settings(ENV | {name: ""})


def test_bad_port_is_rejected():
    with pytest.raises(app.ConfigError, match="DB_PORT"):
        app.connection_settings(ENV | {"DB_PORT": "abc"})


def test_exit_codes(monkeypatch, capsys):
    monkeypatch.setattr(app, "load_dotenv", lambda: None)
    for name in app.REQUIRED:
        monkeypatch.delenv(name, raising=False)
    assert app.main() == 1

    for name, value in ENV.items():
        monkeypatch.setenv(name, value)

    def refuse(**_):
        raise app.psycopg2.OperationalError("refused")

    monkeypatch.setattr(app.psycopg2, "connect", refuse)
    assert app.main() == 2
    assert ENV["DB_PASSWORD"] not in capsys.readouterr().err
