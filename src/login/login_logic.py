import os
from datetime import datetime
import pandas as pd


class LoginLogic:
    def __init__(self):
        self.valid_user = {"admin": "Standar123"}
        self.log_folder = "logs"
        self.log_file = os.path.join(self.log_folder, "login_log.xlsx")

    def authenticate_local(self, username, password):
        """Verifikasi login dan catat ke Excel."""
        is_valid = self.valid_user.get(username) == password
        self.save_log(username, is_valid)
        return is_valid

    def save_log(self, username, success):
        """Simpan hasil login ke Excel lokal."""
        os.makedirs(self.log_folder, exist_ok=True)

        data = {
            "Nama": [username],
            "Tanggal": [datetime.now().strftime("%Y-%m-%d")],
            "Jam": [datetime.now().strftime("%H:%M:%S")],
            "Status Login": ["Berhasil" if success else "Gagal"]
        }

        df_new = pd.DataFrame(data)
        if os.path.exists(self.log_file):
            df_existing = pd.read_excel(self.log_file)
            df = pd.concat([df_existing, df_new], ignore_index=True)
        else:
            df = df_new

        df.to_excel(self.log_file, index=False)
