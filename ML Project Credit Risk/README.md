# DeepScore: Retail Credit Risk Assessment

DeepScore is a credit risk evaluation website built with Python and Oracle 11g XE. It uses Machine Learning to predict loan default probabilities and assigns a credit score to applicants.

## Project Overview

This project demonstrates a full-stack data science workflow:
1.  **Data Generation**: Creating synthetic customer data.
2.  **Database Integration**: Storing application data and results in Oracle 11g.
3.  **Machine Learning**: Training a Random Forest model to predict risk.
4.  **Web Application**: A Streamlit interface for loan applications and banker analytics.

## Setup Instructions

### Prerequisites
-   Python 3.8+
-   Oracle 11g XE (Optional for local testing, code assumes it might not be present)

### 1. Install Dependencies
Open a terminal in the project directory and run:
```bash
pip install -r requirements.txt
```

### 2. Generate Data
Create the synthetic dataset used for training the model:
```bash
python scripts/generate_data.py
```
This creates `data/customer_data.csv`.

### 3. Train the Model
Train the Random Forest Classifier:
```bash
python models/train_model.py
```
This saves `models/credit_model.pkl` and `feature_cols.pkl`.

### 4. Database Setup (Optional)
If you have Oracle 11g XE installed:
1.  Run the `database/setup.sql` script in your Oracle SQL client (e.g., SQL Developer).
2.  Update the connection details in `database/db_utils.py` or sets environment variables (`DB_USER`, `DB_PASSWORD`, `DB_DSN`).

*Note: The application will run in "Mock Mode" if it cannot connect to Oracle, saving data to local CSV files instead.*

### 5. Run the Application
Launch the Streamlit app:
```bash
streamlit run app/main.py
```

## How It Works (For Beginners)

### The Machine Learning Model
We use a **Random Forest Classifier**. Think of it as a committee of decision trees. Each tree looks at customer details (like Income, EMIs) and votes on whether they will default. The "Forest" takes the majority vote to give a probability (e.g., 0.85 chance of default).

### Python & Oracle Connection
We use the `oracledb` library to talk to the Oracle database.
-   **Connection**: We establish a link using a username, password, and DSN (Data Source Name, e.g., `localhost/xe`).
-   **Cursors**: A cursor is like a pointer that lets us execute SQL commands (`INSERT`, `SELECT`) from Python.
-   **Thick Mode**: Older databases like Oracle 11g often require "Thick" mode, which uses Oracle Client libraries. Our code attempts to initialize this mode first.

### Credit Score Logic
The model gives a probability between 0 and 1. We convert this to a score (300-900):
-   **Low Probability of Default** -> **High Score** (Close to 900)
-   **High Probability of Default** -> **Low Score** (Close to 300)

## Project Structure
-   `app/`: Streamlit web application code.
-   `data/`: Generated datasets and mock database files.
-   `database/`: SQL scripts and Python DB helpers.
-   `models/`: Training scripts and saved model files.
-   `scripts/`: Utility scripts (data generation).
