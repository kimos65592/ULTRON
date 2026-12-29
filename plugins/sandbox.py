from dataclasses import dataclass

@dataclass
class TestResult:
    success: bool
    errors: list

class PluginSandbox:
    def test(self, manifest):
        # نسخة المرحلة الأولى فقط.
        # العزل الحقيقي بعملية منفصلة سيأتي في الخطوة التالية.
        return TestResult(success=True, errors=[])
