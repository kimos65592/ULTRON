from dataclasses import dataclass
from typing import Literal
import re

PluginState = Literal[
    "proposed",
    "validated",
    "sandbox_tested",
    "awaiting_approval",
    "approved",
    "active",
    "disabled",
    "removed",
    "rejected",
]

FORBIDDEN_PERMISSIONS = {
    "core_modify",
    "audit_modify",
    "permission_grant",
    "delete_permanent",
    "system_root",
}


@dataclass(frozen=True)
class PluginManifest:
    plugin_id: str
    name: str
    version: str
    description: str
    author: str
    source: str
    entrypoint: str
    permissions: tuple[str, ...] = ()
    max_execution_seconds: int = 10
    network_access: bool = False
    file_access: tuple[str, ...] = ()
    checksum: str = ""
    capabilities: tuple[str, ...] = ()

    def validate(self) -> list[str]:
        errors = []

        required = {
            "plugin_id": self.plugin_id,
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "author": self.author,
            "source": self.source,
            "entrypoint": self.entrypoint,
        }

        for field, value in required.items():
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{field} مطلوب ويجب أن يكون نصاً")

        if self.plugin_id and not re.fullmatch(
            r"[a-zA-Z0-9][a-zA-Z0-9_.-]{1,63}",
            self.plugin_id
        ):
            errors.append("صيغة plugin_id غير صالحة")

        if self.version and not re.fullmatch(
            r"\d+\.\d+\.\d+",
            self.version
        ):
            errors.append("version يجب أن تتبع صيغة مثل 1.0.0")

        if not isinstance(self.max_execution_seconds, int) or isinstance(
            self.max_execution_seconds, bool
        ) or self.max_execution_seconds <= 0:
            errors.append("وقت التنفيذ يجب أن يكون عدداً صحيحاً أكبر من صفر")

        if not isinstance(self.network_access, bool):
            errors.append("network_access يجب أن تكون True أو False")

        if not isinstance(self.permissions, tuple):
            errors.append("permissions يجب أن تكون tuple")

        if not isinstance(self.file_access, tuple):
            errors.append("file_access يجب أن تكون tuple")

        if not isinstance(self.capabilities, tuple):
            errors.append("capabilities يجب أن تكون tuple")

        if isinstance(self.permissions, tuple):
            for permission in self.permissions:
                if not isinstance(permission, str) or not permission.strip():
                    errors.append("توجد صلاحية فارغة أو غير صالحة")

            if set(self.permissions) & FORBIDDEN_PERMISSIONS:
                errors.append("Plugin يطلب صلاحية ممنوعة")

            if self.network_access and "network" not in self.permissions:
                errors.append(
                    "الوصول للشبكة يحتاج صلاحية network صريحة"
                )

            if "delete" in self.permissions and "trash_only" not in self.permissions:
                errors.append(
                    "صلاحية delete تتطلب trash_only"
                )

        if isinstance(self.file_access, tuple):
            for path in self.file_access:
                if not isinstance(path, str) or not path.strip():
                    errors.append("مسار ملف غير صالح")
                elif ".." in path.replace("\\", "/").split("/"):
                    errors.append("مسارات الرجوع للخلف ممنوعة")

        if self.checksum and not re.fullmatch(
            r"[a-fA-F0-9]{64}",
            self.checksum
        ):
            errors.append("checksum يجب أن يكون SHA-256 صالحاً")

        return errors
