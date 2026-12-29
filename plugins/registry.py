ALLOWED = {
    "proposed": {"validated", "rejected", "removed"},
    "validated": {"sandbox_tested", "rejected", "removed"},
    "sandbox_tested": {"awaiting_approval", "rejected", "removed"},
    "awaiting_approval": {"approved", "rejected", "removed"},
    "approved": {"active", "disabled", "removed"},
    "active": {"disabled", "removed"},
    "disabled": {"removed"},
    "rejected": set(),
    "removed": set(),
}

class PluginRegistry:
    def __init__(self):
        self._plugins = {}
        self._states = {}
        self._test_results = {}

    def register(self, manifest):
        if manifest.plugin_id in self._plugins:
            raise ValueError("Plugin مسجل مسبقاً")
        self._plugins[manifest.plugin_id] = manifest
        self._states[manifest.plugin_id] = "proposed"

    def get(self, plugin_id):
        if plugin_id not in self._plugins:
            raise ValueError("Plugin غير موجود")
        return self._plugins[plugin_id]

    def set_state(self, plugin_id, target):
        current = self._states[plugin_id]
        if target not in ALLOWED.get(current, set()):
            raise ValueError(f"انتقال غير مسموح: {current} -> {target}")
        self._states[plugin_id] = target

    def state(self, plugin_id):
        return self._states[plugin_id]

    def set_test_result(self, plugin_id, passed, errors):
        self._test_results[plugin_id] = {"passed": passed, "errors": errors}

    def test_result(self, plugin_id):
        return self._test_results.get(plugin_id)
