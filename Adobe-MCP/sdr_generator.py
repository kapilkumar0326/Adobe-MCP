from openpyxl import Workbook


class SDRGenerator:

    def generate(self, rsid, evars, props, events):

        wb = Workbook()

        # ==========================================
        # eVars
        # ==========================================

        ws = wb.active
        ws.title = "eVars"

        self.write_sheet(ws, evars)

        # ==========================================
        # Props
        # ==========================================

        ws = wb.create_sheet("Props")

        self.write_sheet(ws, props)

        # ==========================================
        # Events
        # ==========================================

        ws = wb.create_sheet("Events")

        self.write_sheet(ws, events)

        from pathlib import Path

        filename = Path.home() / "Desktop" / f"SDR_{rsid}.xlsx"

        print("Saving to:", filename)

        wb.save(filename)

        return str(filename)

    # ==========================================
    # Generic Sheet Writer
    # ==========================================

    def write_sheet(self, ws, data):

        if not data:
            return

        headers = list(data[0].keys())

        ws.append(headers)

        for row in data:

            values = []

            for header in headers:

                value = row.get(header)

                if isinstance(value, list):
                    value = ", ".join(str(v) for v in value)

                elif isinstance(value, dict):
                    value = str(value)

                values.append(value)

            ws.append(values)