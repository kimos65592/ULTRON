from .validator import PluginValidator
from .sandbox import PluginSandbox

class PluginTester:
    def __init__(self, validator=None, sandbox=None):
        self.validator = validator or PluginValidator()
        self.sandbox = sandbox or PluginSandbox()

    def validate(self, manifest):
        return self.validator.validate(manifest)

    def test(self, manifest):
        return self.sandbox.test(manifest)
