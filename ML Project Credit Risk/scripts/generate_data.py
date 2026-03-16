import pandas as pd
import numpy as np
from faker import Faker
import random

# Initialize Faker
fake = Faker()

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_customer_data(num_records=1000):
    data = []
    
    for _ in range(num_records):
        # Feature Generation
        monthly_income = np.random.randint(2000, 20000)  # Monthly income in USD
        existing_emis = np.random.randint(0, int(monthly_income * 0.5)) # EMIs shouldn't exceed 50% of income typically
        employment_years = np.random.randint(0, 40)
        credit_card_utilization = np.round(np.random.uniform(0, 1), 2) # 0 to 100%
        late_payment_history = np.random.randint(0, 10) # Number of late payments in last 2 years
        
        # Simulate Target Variable (Default Probability) based on logic
        # Logic: High utilization, low income, high EMIs, low employment, high late payments -> Higher Risk
        
        # Base probability
        prob_default = 0.1
        
        # Adjust based on features
        if credit_card_utilization > 0.8:
            prob_default += 0.3
        elif credit_card_utilization > 0.5:
            prob_default += 0.1
            
        if existing_emis > (monthly_income * 0.4):
            prob_default += 0.2
            
        if employment_years < 2:
            prob_default += 0.1
            
        if late_payment_history > 2:
            prob_default += 0.2
        elif late_payment_history > 5:
            prob_default += 0.4
            
        if monthly_income < 4000:
            prob_default += 0.1
            
        # Clip probability between 0 and 1
        prob_default = min(max(prob_default, 0), 0.95)
        
        # Random adjustment/noise
        prob_default += np.random.normal(0, 0.05)
        prob_default = min(max(prob_default, 0), 1)
        
        # Assign Default Label (0: No Default, 1: Default) based on probability
        default_status = 1 if np.random.rand() < prob_default else 0

        customer_id = fake.uuid4()
        name = fake.name()
        
        data.append({
            'CUSTOMER_ID': customer_id,
            'NAME': name,
            'MONTHLY_INCOME': monthly_income,
            'EXISTING_EMIS': existing_emis,
            'EMPLOYMENT_YEARS': employment_years,
            'CREDIT_CARD_UTILIZATION': credit_card_utilization,
            'LATE_PAYMENT_HISTORY': late_payment_history,
            'DEFAULT_PROBABILITY': round(prob_default, 4), # Keeping the probability for reference
            'DEFAULT_STATUS': default_status # Target variable for classification
        })
        
    df = pd.DataFrame(data)
    
    # Save to CSV
    output_path = 'data/customer_data.csv'
    df.to_csv(output_path, index=False)
    print(f"Successfully generated {num_records} records in '{output_path}'")
    return df

if __name__ == "__main__":
    generate_customer_data()
