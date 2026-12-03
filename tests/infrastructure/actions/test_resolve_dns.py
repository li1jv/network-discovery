from unittest.mock import Mock

from infrastructure.actions.resolve_dns import ResolveDns


def test_resolve_dns_returns_observation_with_resolved_addresses():
    resolver = Mock()
    resolver.resolve.return_value = [
        Mock(to_text=Mock(return_value="192.0.0.10")),
        Mock(to_text=Mock(return_value="192.0.0.11")),
    ]
    action = ResolveDns("app.example.com", resolver=resolver)

    observation = action.run()

    resolver.resolve.assert_called_once_with("app.example.com", "A")

    assert observation.domain == "app.example.com"
    assert observation.addresses == (
        "192.0.0.10",
        "192.0.0.11",
    )
