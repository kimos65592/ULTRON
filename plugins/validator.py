from dataclasses import dataclass

FORBIDDEN = {
    "core_modify",
    "audit_modify",
    "permission_grant",
    "delete_permanent",
    "system_root",
}

@dataclass
class ValidationResult:
    success: bool
    errors: list

class PluginValidator:
    def validate(self, manifest):
        errors = []

        if not manifest.plugin_id.strip():
            errors.append("plugin_id مطلوب")
        if not manifest.entrypoint.strip():
            errors.append("entrypoint مطلوب")
        if manifest.max_execution_seconds <= 0:
            errors.append("وقت التنفيذ يجب أن يكون أكبر من صفر")

        forbidden = FORBIDDEN & set(manifest.permissions)
        if forbidden:
            errors.append(f"صلاحيات ممنوعة: {sorted(forbidden)}")

        if manifest.network_access and "network" not in manifest.permissions:
            errors.append("الوصول للشبكة يحتاج صلاحية network صريحة")

        if "delete" in manifest.permissions and "trash_only" not in manifest.permissions:
            errors.append("الحذف مسموح للسلة فقط")

        return ValidationResult(success=not errors, errors=errors)
