from .registry import PluginRegistry
from .tester import PluginTester
from .sandbox import TestResult

class PluginManager:
    def __init__(self, registry=None, tester=None):
        self.registry = registry or PluginRegistry()
        self.tester = tester or PluginTester()
        self._running_tasks = {}
        self._revoked_sessions = set()

    def propose(self, manifest):
        self.registry.register(manifest)
        return manifest.plugin_id

    def state(self, plugin_id):
        return self.registry.state(plugin_id)

    def validate(self, plugin_id):
        manifest = self.registry.get(plugin_id)
        result = self.tester.validate(manifest)
        self.registry.set_state(
            plugin_id,
            "validated" if result.success else "rejected"
        )
        return result

    def run_sandbox_test(self, plugin_id):
        if self.registry.state(plugin_id) != "validated":
            return TestResult(
                success=False,
                errors=["يجب اجتياز التحقق أولاً"]
            )
        manifest = self.registry.get(plugin_id)
        result = self.tester.test(manifest)
        self.registry.set_test_result(plugin_id, result.success, result.errors)
        self.registry.set_state(
            plugin_id,
            "sandbox_tested" if result.success else "rejected"
        )
        return result

    def request_approval(self, plugin_id):
        if self.registry.state(plugin_id) != "sandbox_tested":
            return False
        self.registry.set_state(plugin_id, "awaiting_approval")
        return True

    def grant_approval(self, plugin_id, user_approved=False):
        if self.registry.state(plugin_id) != "awaiting_approval":
            return False
        if not user_approved:
            return False
        self.registry.set_state(plugin_id, "approved")
        return True

    def activate(self, plugin_id):
        if self.registry.state(plugin_id) != "approved":
            return False
        self.registry.set_state(plugin_id, "active")
        return True

    def disable(self, plugin_id):
        self._revoke(plugin_id)
        self.registry.set_state(plugin_id, "disabled")

    def remove(self, plugin_id):
        self._revoke(plugin_id)
        self.registry.set_state(plugin_id, "removed")

    def _revoke(self, plugin_id):
        self._running_tasks.pop(plugin_id, None)
        self._revoked_sessions.add(plugin_id)
