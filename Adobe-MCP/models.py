from dataclasses import dataclass
from typing import Optional


@dataclass
class DataElement:
    """
    Represents one Adobe Launch Data Element.
    """

    name: str
    path: str
    datatype: str
    description: str = ""
    enabled: bool = True
    storage_duration: str = "none"

    def to_dict(self):

        return {
            "name": self.name,
            "path": self.path,
            "datatype": self.datatype,
            "description": self.description,
            "enabled": self.enabled,
            "storage_duration": self.storage_duration
        }