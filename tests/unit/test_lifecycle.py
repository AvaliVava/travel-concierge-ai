import logging
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from starlette.requests import Request

from travel_concierge_api.api.dependencies import AppDependencies, get_session
from travel_concierge_api.main import create_app
from travel_concierge_database import session as database_session
from travel_concierge_database.session import DatabaseResources

pytestmark = pytest.mark.unit


def test_factory_is_lazy_and_each_lifespan_closes_once(settings):
    allocated = []

    def factory(config):
        resource = DatabaseResources(engine=Mock(), session_factory=Mock())
        allocated.append(resource)
        return resource

    app = create_app(settings, dependencies=AppDependencies(resource_factory=factory))
    assert allocated == []
    for _ in range(2):
        with TestClient(app) as client:
            assert app.state.started
            assert client.get("/health/live").status_code == 200
        assert not app.state.started
        assert app.state.resources is None
    assert len(allocated) == 2
    for resource in allocated:
        resource.engine.dispose.assert_called_once_with()


def test_default_resources_construct_and_dispose_without_connecting(settings):
    app = create_app(settings)
    with TestClient(app) as client:
        engine = app.state.resources.engine
        assert engine.pool.checkedout() == 0
        assert client.get("/health/live").json() == {"status": "ok"}
        assert client.get("/health/ready").status_code == 503
        assert engine.pool.checkedout() == 0
    assert app.state.resources is None


def test_partial_resource_construction_disposes_engine(settings, monkeypatch):
    engine = Mock()
    monkeypatch.setattr(database_session, "create_engine", Mock(return_value=engine))
    monkeypatch.setattr(database_session, "sessionmaker", Mock(side_effect=RuntimeError("synthetic failure")))
    with pytest.raises(RuntimeError):
        database_session.create_database_resources(settings)
    engine.dispose.assert_called_once_with()


@pytest.mark.parametrize("stage", ["startup", "shutdown"])
def test_resource_errors_are_sanitized(settings, resources, caplog, stage):
    sentinel = "private-resource-error-sentinel"
    factory = Mock(return_value=resources)
    if stage == "startup":
        factory.side_effect = RuntimeError(sentinel)
    else:
        resources.engine.dispose.side_effect = RuntimeError(sentinel)
    app = create_app(settings, dependencies=AppDependencies(resource_factory=factory))
    with caplog.at_level(logging.ERROR, logger="travel_concierge_api"):
        with pytest.raises(RuntimeError) as error:
            with TestClient(app):
                pass
    assert sentinel not in str(error.value)
    assert sentinel not in caplog.text
    assert app.state.resources is None
    assert not app.state.started


@pytest.mark.parametrize("failure", [False, True])
def test_future_request_session_always_rolls_back_and_closes(settings, resources, failure):
    session = Mock()
    resources.session_factory.return_value = session
    app = create_app(settings, dependencies=AppDependencies(resource_factory=lambda config: resources))
    with TestClient(app):
        dependency = get_session(Request({"type": "http", "app": app}))
        assert next(dependency) is session
        if failure:
            with pytest.raises(RuntimeError):
                dependency.throw(RuntimeError("synthetic request failure"))
        else:
            dependency.close()
    session.rollback.assert_called_once_with()
    session.close.assert_called_once_with()
    session.commit.assert_not_called()


def test_session_close_still_runs_when_rollback_fails(settings, resources):
    session = Mock()
    session.rollback.side_effect = RuntimeError("synthetic rollback failure")
    resources.session_factory.return_value = session
    app = create_app(settings, dependencies=AppDependencies(resource_factory=lambda config: resources))
    with TestClient(app):
        dependency = get_session(Request({"type": "http", "app": app}))
        next(dependency)
        with pytest.raises(RuntimeError):
            dependency.close()
    session.close.assert_called_once_with()
