import unittest

from plugins.manifest import PluginManifest
from plugins.manager import PluginManager

def make_manifest(plugin_id="test_plugin", **overrides):
    data = {
        "plugin_id": plugin_id,
        "name": "Test Plugin",
        "version": "1.0.0",
        "description": "Plugin for automated tests",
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

class FailingSandboxTester:
    def validate(self, manifest):
        return type("Result", (), {"success": True, "errors": []})()

    def test(self, manifest):
        return type("Result", (), {
            "success": False,
            "errors": ["Sandbox execution failed"]
        })()

def approved_manager():
    manager = PluginManager()
    manifest = make_manifest()
    manager.propose(manifest)
    manager.validate(manifest.plugin_id)
    manager.run_sandbox_test(manifest.plugin_id)
    manager.request_approval(manifest.plugin_id)
    manager.grant_approval(manifest.plugin_id, True)
    manager.activate(manifest.plugin_id)
    return manager, manifest

class TestPluginLifecycle(unittest.TestCase):
    def test_new_plugin_starts_as_proposed(self):
        manager = PluginManager()
        manifest = make_manifest()
        manager.propose(manifest)
        self.assertEqual(manager.state(manifest.plugin_id), "proposed")

    def test_plugin_cannot_activate_without_approval(self):
        manager = PluginManager()
        manifest = make_manifest()
        manager.propose(manifest)
        self.assertFalse(manager.activate(manifest.plugin_id))
        self.assertEqual(manager.state(manifest.plugin_id), "proposed")

    def test_forbidden_permission_is_rejected(self):
        manager = PluginManager()
        manifest = make_manifest(permissions=("core_modify",))
        manager.propose(manifest)
        result = manager.validate(manifest.plugin_id)
        self.assertFalse(result.success)
        self.assertEqual(manager.state(manifest.plugin_id), "rejected")

    def test_network_requires_explicit_permission(self):
        manager = PluginManager()
        manifest = make_manifest(network_access=True)
        manager.propose(manifest)
        result = manager.validate(manifest.plugin_id)
        self.assertFalse(result.success)
        self.assertEqual(manager.state(manifest.plugin_id), "rejected")

    def test_failed_sandbox_never_reaches_approval(self):
        manager = PluginManager(tester=FailingSandboxTester())
        manifest = make_manifest()
        manager.propose(manifest)
        manager.validate(manifest.plugin_id)
        result = manager.run_sandbox_test(manifest.plugin_id)
        self.assertFalse(result.success)
        self.assertEqual(manager.state(manifest.plugin_id), "rejected")
        self.assertFalse(manager.activate(manifest.plugin_id))

    def test_user_approval_is_required_before_activation(self):
        manager = PluginManager()
        manifest = make_manifest()
        manager.propose(manifest)
        self.assertTrue(manager.validate(manifest.plugin_id).success)
        self.assertTrue(manager.run_sandbox_test(manifest.plugin_id).success)
        self.assertTrue(manager.request_approval(manifest.plugin_id))
        self.assertEqual(manager.state(manifest.plugin_id), "awaiting_approval")
        self.assertFalse(manager.grant_approval(manifest.plugin_id, user_approved=False))
        self.assertFalse(manager.activate(manifest.plugin_id))

    def test_approved_plugin_can_be_activated(self):
        manager = PluginManager()
        manifest = make_manifest()
        manager.propose(manifest)
        manager.validate(manifest.plugin_id)
        manager.run_sandbox_test(manifest.plugin_id)
        manager.request_approval(manifest.plugin_id)
        self.assertTrue(manager.grant_approval(manifest.plugin_id, user_approved=True))
        self.assertTrue(manager.activate(manifest.plugin_id))
        self.assertEqual(manager.state(manifest.plugin_id), "active")

    def test_disabled_plugin_cannot_be_activated_directly(self):
        manager, manifest = approved_manager()
        manager.disable(manifest.plugin_id)
        self.assertEqual(manager.state(manifest.plugin_id), "disabled")
        self.assertFalse(manager.activate(manifest.plugin_id))

    def test_removed_plugin_is_terminal(self):
        manager = PluginManager()
        manifest = make_manifest()
        manager.propose(manifest)
        manager.remove(manifest.plugin_id)
        self.assertEqual(manager.state(manifest.plugin_id), "removed")
        self.assertFalse(manager.activate(manifest.plugin_id))

    def test_duplicate_plugin_id_is_rejected(self):
        manager = PluginManager()
        manifest = make_manifest()
        manager.propose(manifest)
        with self.assertRaises(ValueError):
            manager.propose(manifest)

if __name__ == "__main__":
    unittest.main()
