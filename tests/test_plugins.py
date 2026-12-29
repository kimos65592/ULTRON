
import pytest

from plugins.manifest import PluginManifest
from plugins.manager import PluginManager


def make_manifest(plugin_id="test_plugin", **overrides):
    data = {
        "plugin_id": plugin_id,
        "name": "Test Plugin",
        "version": "1.0.0",
        "description": "Plugin for ULTRON tests",
        "author": "ULTRON Builder",
        "source": "internal",
        "entrypoint": "plugin.run",
        "permissions": (),
        "max_execution_seconds": 10,
        "network_access": False,
        "file_access": (),
        "checksum": "",
        "capabilities": (),
    }
    data.update(overrides)
    return PluginManifest(**data)


class FailingTester:
    """محاكاة فشل اختبار الإضافة."""

    def validate(self, manifest):
        return type("Result", (), {
            "success": True,
            "errors": []
        })()

    def test(self, manifest):
        return type("Result", (), {
            "success": False,
            "errors": ["Sandbox execution failed"]
        })()


def test_new_plugin_starts_as_proposed():
    manager = PluginManager()
    manifest = make_manifest()

    manager.propose(manifest)

    assert manager.state(manifest.plugin_id) == "proposed"


def test_duplicate_plugin_id_is_rejected():
    manager = PluginManager()
    manifest = make_manifest()

    manager.propose(manifest)

    with pytest.raises(ValueError):
        manager.propose(manifest)


def test_plugin_cannot_activate_without_approval():
    manager = PluginManager()
    manifest = make_manifest()

    manager.propose(manifest)

    assert manager.activate(manifest.plugin_id) is False
    assert manager.state(manifest.plugin_id) == "proposed"


def test_forbidden_permission_is_rejected():
    manager = PluginManager()
    manifest = make_manifest(
        permissions=("core_modify",)
    )

    manager.propose(manifest)
    result = manager.validate(manifest.plugin_id)

    assert result.success is False
    assert manager.state(manifest.plugin_id) == "rejected"


def test_network_requires_explicit_permission():
    manager = PluginManager()
    manifest = make_manifest(network_access=True)

    manager.propose(manifest)
    result = manager.validate(manifest.plugin_id)

    assert result.success is False
    assert manager.state(manifest.plugin_id) == "rejected"


def test_invalid_execution_time_is_rejected():
    manager = PluginManager()
    manifest = make_manifest(max_execution_seconds=0)

    manager.propose(manifest)
    result = manager.validate(manifest.plugin_id)

    assert result.success is False
    assert manager.state(manifest.plugin_id) == "rejected"


def test_failed_sandbox_never_reaches_approval():
    manager = PluginManager(tester=FailingTester())
    manifest = make_manifest()

    manager.propose(manifest)
    manager.validate(manifest.plugin_id)

    result = manager.run_sandbox_test(manifest.plugin_id)

    assert result.success is False
    assert manager.state(manifest.plugin_id) == "rejected"
    assert manager.activate(manifest.plugin_id) is False


def test_user_approval_is_required_before_activation():
    manager = PluginManager()
    manifest = make_manifest()

    manager.propose(manifest)

    assert manager.validate(manifest.plugin_id).success
    assert manager.run_sandbox_test(manifest.plugin_id).success

    assert manager.request_approval(manifest.plugin_id) is True
    assert manager.state(manifest.plugin_id) == "awaiting_approval"

    assert manager.grant_approval(
        manifest.plugin_id,
        user_approved=False
    ) is False

    assert manager.activate(manifest.plugin_id) is False


def test_approved_plugin_can_be_activated():
    manager = PluginManager()
    manifest = make_manifest()

    manager.propose(manifest)
    manager.validate(manifest.plugin_id)
    manager.run_sandbox_test(manifest.plugin_id)
    manager.request_approval(manifest.plugin_id)

    assert manager.grant_approval(
        manifest.plugin_id,
        user_approved=True
    ) is True

    assert manager.activate(manifest.plugin_id) is True
    assert manager.state(manifest.plugin_id) == "active"


def test_disabled_plugin_cannot_be_activated_directly():
    manager = PluginManager()
    manifest = make_manifest()

    manager.propose(manifest)
    manager.validate(manifest.plugin_id)
    manager.run_sandbox_test(manifest.plugin_id)
    manager.request_approval(manifest.plugin_id)
    manager.grant_approval(manifest.plugin_id, True)
    manager.activate(manifest.plugin_id)

    manager.disable(manifest.plugin_id)

    assert manager.state(manifest.plugin_id) == "disabled"
    assert manager.activate(manifest.plugin_id) is False


def test_removed_plugin_is_terminal():
    manager = PluginManager()
    manifest = make_manifest()

    manager.propose(manifest)
    manager.remove(manifest.plugin_id)

    assert manager.state(manifest.plugin_id) == "removed"
    assert manager.activate(manifest.plugin_id) is False


def test_unknown_plugin_raises_error():
    manager = PluginManager()

    with pytest.raises(ValueError):
        manager.state("unknown_plugin")
