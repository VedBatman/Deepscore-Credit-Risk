import oracledb
import os
import pandas as pd
from datetime import datetime

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.mock_mode = False

    def connect(self):
        """Attempts to connect to Oracle DB. Falls back to mock mode if connection fails."""
        try:
            # Enable Thick mode required for Oracle 11g
            try:
                oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_11_2")
            except Exception as e:
                # If it is already initialized, we can safely ignore the error
                pass 

            # Connect using your specific credentials
            self.connection = oracledb.connect(
                user="CREDIT RISK",
                password="creditrisk",
                dsn="localhost/xe"
            )
            print("Successfully connected to Oracle Database")
            self.mock_mode = False
            
        except Exception as e:
            print(f"Failed to connect to Oracle DB: {e}")
            print("Switching to MOCK MODE. Data will be saved to local CSV files instead.")
            self.mock_mode = True

    def close(self):
        if self.connection:
            self.connection.close()

    def insert_application(self, data: dict):
        """
        Inserts application data into CUSTOMER_DATA.
        Returns the APPLICATION_ID.
        """
        if self.mock_mode:
            # Mock implementation: Save to CSV
            df = pd.DataFrame([data])
            file_path = 'data/mock_customer_data.csv'
            
            # Application ID simulation
            if os.path.exists(file_path):
                existing_df = pd.read_csv(file_path)
                app_id = existing_df['APPLICATION_ID'].max() + 1
                df['APPLICATION_ID'] = app_id
                df.to_csv(file_path, mode='a', header=False, index=False)
            else:
                app_id = 1
                df['APPLICATION_ID'] = app_id
                df.to_csv(file_path, index=False)
            
            return app_id

        else:
            # Real Oracle implementation
            cursor = self.connection.cursor()
            # Assuming sequence/trigger handles ID generation or using RETURNING INTO
            sql = """
                INSERT INTO CUSTOMER_DATA (CUSTOMER_ID, NAME, MONTHLY_INCOME, EXISTING_EMIS, EMPLOYMENT_YEARS, CREDIT_CARD_UTILIZATION, LATE_PAYMENT_HISTORY)
                VALUES (:1, :2, :3, :4, :5, :6, :7)
                RETURNING APPLICATION_ID INTO :8
            """
            app_id_var = cursor.var(oracledb.NUMBER)
            cursor.execute(sql, (
                data['CUSTOMER_ID'], data['NAME'], data['MONTHLY_INCOME'], data['EXISTING_EMIS'],
                data['EMPLOYMENT_YEARS'], data['CREDIT_CARD_UTILIZATION'], data['LATE_PAYMENT_HISTORY'],
                app_id_var
            ))
            self.connection.commit()
            return app_id_var.getvalue()[0]

    def insert_risk_result(self, app_id, result: dict):
        """
        Inserts prediction results into RISK_RESULTS.
        """
        if self.mock_mode:
            # Mock implementation
            result['APPLICATION_ID'] = app_id
            df = pd.DataFrame([result])
            file_path = 'data/mock_risk_results.csv'
            
            if os.path.exists(file_path):
                df.to_csv(file_path, mode='a', header=False, index=False)
            else:
                df.to_csv(file_path, index=False)
        else:
            # Real Oracle implementation
            cursor = self.connection.cursor()
            sql = """
                INSERT INTO RISK_RESULTS (APPLICATION_ID, DEFAULT_PROBABILITY, CREDIT_SCORE, RISK_CATEGORY)
                VALUES (:1, :2, :3, :4)
            """
            cursor.execute(sql, (
                app_id, result['DEFAULT_PROBABILITY'], result['CREDIT_SCORE'], result['RISK_CATEGORY']
            ))
            self.connection.commit()