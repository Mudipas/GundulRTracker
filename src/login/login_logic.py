# import os
# from datetime import datetime
# import pandas as pd


# class LoginLogic:
#     def __init__(self):
#         self.valid_user = {"admin": "Standar123"}
#         self.log_folder = "logs"
#         self.log_file = os.path.join(self.log_folder, "login_log.xlsx")

#     def authenticate_local(self, username, password):
#         """Verifikasi login dan catat ke Excel."""
#         is_valid = self.valid_user.get(username) == password
#         self.save_log(username, is_valid)
#         return is_valid

#     def save_log(self, username, success):
#         """Simpan hasil login ke Excel lokal."""
#         os.makedirs(self.log_folder, exist_ok=True)

#         data = {
#             "Nama": [username],
#             "Tanggal": [datetime.now().strftime("%Y-%m-%d")],
#             "Jam": [datetime.now().strftime("%H:%M:%S")],
#             "Status Login": ["Berhasil" if success else "Gagal"]
#         }

#         df_new = pd.DataFrame(data)
#         if os.path.exists(self.log_file):
#             df_existing = pd.read_excel(self.log_file)
#             df = pd.concat([df_existing, df_new], ignore_index=True)
#         else:
#             df = df_new

#         df.to_excel(self.log_file, index=False)
import os
from datetime import datetime

class LoginLogic:
    def __init__(self):
        self.valid_user = {"admin": "Standar123"}
        # Simpan di folder proyek: D:\Work\GundulTracker\logs
        self.log_folder = "logs"
        self.log_file_xlsx = os.path.join(self.log_folder, "login_log.xlsx")
        self.log_file_csv  = os.path.join(self.log_folder, "login_log.csv")

    def authenticate_local(self, username, password):
        is_valid = self.valid_user.get(username) == password
        self.save_log(username, is_valid)
        return is_valid

    def save_log(self, username, success: bool):
        """
        Simpan log ke Excel (XLSX) dengan lazy-import openpyxl.
        Jika openpyxl belum tersedia atau error, fallback menulis ke CSV.
        """
        os.makedirs(self.log_folder, exist_ok=True)
        tanggal = datetime.now().strftime("%Y-%m-%d")
        jam     = datetime.now().strftime("%H:%M:%S")
        status  = "Berhasil" if success else "Gagal"

        try:
            from openpyxl import Workbook, load_workbook

            if os.path.exists(self.log_file_xlsx):
                wb = load_workbook(self.log_file_xlsx)
                ws = wb.active
                # opsional: validasi header
                if ws.max_row == 0 or [c.value for c in ws[1]] != ["Nama", "Tanggal", "Jam", "Status Login"]:
                    ws.insert_rows(1)
                    ws.cell(row=1, column=1, value="Nama")
                    ws.cell(row=1, column=2, value="Tanggal")
                    ws.cell(row=1, column=3, value="Jam")
                    ws.cell(row=1, column=4, value="Status Login")
            else:
                wb = Workbook()
                ws = wb.active
                ws.title = "LoginLog"
                ws.append(["Nama", "Tanggal", "Jam", "Status Login"])

            ws.append([username, tanggal, jam, status])
            wb.save(self.log_file_xlsx)

        except Exception:
            # Fallback cepat ke CSV supaya tidak menahan UI
            header_needed = not os.path.exists(self.log_file_csv)
            with open(self.log_file_csv, "a", encoding="utf-8", newline="") as f:
                if header_needed:
                    f.write("Nama,Tanggal,Jam,Status Login\n")
                f.write(f"{username},{tanggal},{jam},{status}\n")
