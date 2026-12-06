import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Generate fake server logs
np.random.seed(42)
ips = [f"192.168.1.{random.randint(1, 100)}" for _ in range(20)] + [f"10.0.0.{random.randint(1, 50)}" for _ in range(5)]
statuses = ['SUCCESS'] * 200 + ['FAILED'] * 800

data = {
    'timestamp': [datetime.now() - timedelta(minutes=random.randint(1, 10000)) for _ in range(1000)],
    'ip_address': [random.choice(ips) for _ in range(1000)],
    'login_status': [random.choice(statuses) for _ in range(1000)],
    'user_agent': ['Mozilla/5.0' if random.random() > 0.3 else 'curl/7.68.0' for _ in range(1000)],
    'aws_region': ['us-east-1'] * 1000
}

df_raw = pd.DataFrame(data)
df_raw.to_csv('raw_aws_access_logs.csv', index=False)