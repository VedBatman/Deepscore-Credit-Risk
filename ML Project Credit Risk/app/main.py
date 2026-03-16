import streamlit as st
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import sys
import os

# Add project root to path to import local modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.db_utils import DatabaseManager

# Page Configuration
st.set_page_config(
    page_title="DeepScore - Credit Risk Evaluation",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load Model
@st.cache_resource
def load_model():
    try:
        model = joblib.load('models/credit_model.pkl')
        features = joblib.load('models/feature_cols.pkl')
        return model, features
    except FileNotFoundError:
        st.error("Model not found. Please run 'models/train_model.py' first.")
        return None, None

model, feature_cols = load_model()

# Database Connection
@st.cache_resource
def get_db_manager():
    db = DatabaseManager()
    db.connect()
    return db

db_manager = get_db_manager()

def calculate_credit_score(probability):
    """
    Convert default probability (0-1) to a credit score (0-900).
    Higher probability of default -> Lower score.
    """
    # Simple linear transformation
    # If prob = 0, score = 900
    # If prob = 1, score = 300 (minimum score)
    score = 900 - (probability * 600)
    return int(max(300, min(900, score)))

def main():
    st.title("💳 DeepScore: Retail Credit Risk Assessment")
    
    # Sidebar Navigation
    page = st.sidebar.selectbox("Choose a Page", ["Loan Application", "Banker Dashboard"])
    
    if page == "Loan Application":
        st.header("📝 New Loan Application")
        
        with st.form("application_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                customer_id = st.text_input("Customer ID", value=f"CUST-{np.random.randint(10000, 99999)}")
                name = st.text_input("Full Name", value="Elon Musk")
                monthly_income = st.number_input("Monthly Income ($)", min_value=0, value=5000)
                employment_years = st.number_input("Employment Years", min_value=0, max_value=50, value=5)
            
            with col2:
                existing_emis = st.number_input("Existing Monthly EMIs ($)", min_value=0, value=500)
                credit_card_utilization = st.slider("Credit Card Utilization (%)", 0.0, 1.0, 0.3, 0.01)
                late_payment_history = st.number_input("Late Payments in last 2 years", min_value=0, value=0)
            
            submitted = st.form_submit_button("Submit Application")
            
            if submitted:
                if model:
                    # Prepare input data
                    input_data = pd.DataFrame([{
                        'MONTHLY_INCOME': monthly_income,
                        'EXISTING_EMIS': existing_emis,
                        'EMPLOYMENT_YEARS': employment_years,
                        'CREDIT_CARD_UTILIZATION': credit_card_utilization,
                        'LATE_PAYMENT_HISTORY': late_payment_history
                    }])[feature_cols] # Ensure correct column order
                    
                    # Predict
                    prob_default = model.predict_proba(input_data)[0][1]
                    credit_score = calculate_credit_score(prob_default)
                    
                    if prob_default < 0.2:
                        risk_category = "Low Risk"
                        color = "green"
                    elif prob_default < 0.5:
                        risk_category = "Medium Risk"
                        color = "orange"
                    else:
                        risk_category = "High Risk"
                        color = "red"
                    
                    # Display Result
                    st.success("Application Processed Successfully!")
                    st.metric(label="Credit Score", value=credit_score, delta=f"{risk_category}", delta_color="inverse")
                    st.progress(int(credit_score / 900 * 100))
                    
                    st.write(f"Estimated Probability of Default: **{prob_default:.2%}**")
                    
                    # Save to Database
                    app_data = {
                        'CUSTOMER_ID': customer_id,
                        'NAME': name,
                        'MONTHLY_INCOME': monthly_income,
                        'EXISTING_EMIS': existing_emis,
                        'EMPLOYMENT_YEARS': employment_years,
                        'CREDIT_CARD_UTILIZATION': credit_card_utilization,
                        'LATE_PAYMENT_HISTORY': late_payment_history
                    }
                    
                    try:
                        app_id = db_manager.insert_application(app_data)
                        
                        result_data = {
                            'DEFAULT_PROBABILITY': float(prob_default),
                            'CREDIT_SCORE': int(credit_score),
                            'RISK_CATEGORY': risk_category
                        }
                        db_manager.insert_risk_result(app_id, result_data)
                        
                        if db_manager.mock_mode:
                             st.info("Data saved to local CSV (Mock Mode) - Oracle DB unavailable.")
                        else:
                             st.success(f"Data saved to Oracle Database (Application ID: {app_id})")
                             
                    except Exception as e:
                        st.error(f"Error saving to database: {e}")

                else:
                    st.error("Model is not loaded.")

    elif page == "Banker Dashboard":
        st.header("📊 Banker Dashboard")
        
        if model:
            st.subheader("Feature Importance Analysis")
            st.write("Understand what factors contribute most to the risk assessment.")
            
            # Get feature importance
            importances = model.feature_importances_
            feature_imp_df = pd.DataFrame({
                'Feature': feature_cols,
                'Importance': importances
            }).sort_values(by='Importance', ascending=False)
            
            # Plot
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.barh(feature_imp_df['Feature'], feature_imp_df['Importance'], color='skyblue')
            ax.set_xlabel('Importance Score')
            ax.set_title('Top Risk Factors')
            ax.invert_yaxis()
            st.pyplot(fig)
            
            st.write("The chart shows the relative importance of each feature in predicting loan default. Higher bars indicate greater influence.")
            
            st.subheader("Recent Applications (Mock Data View)")
            if os.path.exists('data/mock_customer_data.csv'):
                 st.dataframe(pd.read_csv('data/mock_customer_data.csv').tail(10))
            else:
                 st.write("No application data found yet.")

if __name__ == "__main__":
    main()
