import json
from models import DataElement


class JSONParser:

    def __init__(self):
        self.data_elements = []

    def parse_file(self, file_path):

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.data_elements = []

        self._flatten(data)

        return self.data_elements

    def _flatten(self, value, current_path=""):

        # -----------------------------
        # Dictionary
        # -----------------------------

        if isinstance(value, dict):

            for key, val in value.items():

                if current_path:
                    new_path = f"{current_path}.{key}"
                else:
                    new_path = key

                self._flatten(val, new_path)

        # -----------------------------
        # List
        # -----------------------------

        elif isinstance(value, list):

            name = current_path.split(".")[-1]

            self.data_elements.append(
                DataElement(
                    name=name,
                    path=current_path,
                    datatype="array",
                    description=f"Launch Data Element for {current_path}"
                )
            )

        # -----------------------------
        # Primitive Value
        # -----------------------------

        else:

            datatype = self.get_datatype(value)

            name = current_path.split(".")[-1]

            self.data_elements.append(
                DataElement(
                    name=name,
                    path=current_path,
                    datatype=datatype,
                    description=f"Launch Data Element for {current_path}"
                )
            )

    def get_datatype(self, value):

        if isinstance(value, bool):
            return "boolean"

        if isinstance(value, int):
            return "number"

        if isinstance(value, float):
            return "number"

        if isinstance(value, str):
            return "string"

        if isinstance(value, dict):
            return "object"

        if isinstance(value, list):
            return "array"

        return "unknown"

    def print_data_elements(self):

        print("\n==============================")
        print("Data Elements")
        print("==============================\n")

        for element in self.data_elements:

            print(f"Name : {element.name}")
            print(f"Path : {element.path}")
            print(f"Type : {element.datatype}")
            print("----------------------------")