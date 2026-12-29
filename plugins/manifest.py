from dataclasses import dataclass

@dataclass(frozen=True)
class PluginManifest:
    plugin_id: str
    name: str
    version: str
    description: str
    author: str
    source: str
    entrypoint: str
    permissions: tuple = ()
    max_execution_seconds: int = 10
    network_access: bool = False
    file_access: tuple = ()
    checksum: str = ""
    capabilities: tuple = ()
