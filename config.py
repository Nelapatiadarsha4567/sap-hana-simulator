# config.py
# This file manages Dev, QA, Prod environments

import os

# Currently active environment
ENV = os.getenv("APP_ENV", "dev")

# Database settings for each environment
CONFIG = {
    "dev": {
        "db_url": "sqlite:///dev_database.db",
        "debug": True,
        "env_name": "Development"
    },
    "qa": {
        "db_url": "sqlite:///qa_database.db",
        "debug": False,
        "env_name": "Quality Assurance"
    },
    "prod": {
        "db_url": "sqlite:///prod_database.db",
        "debug": False,
        "env_name": "Production"
    }
}

# Get current environment settings
def get_config():
    return CONFIG[ENV]

# Print which environment is active
print(f"Running in: {CONFIG[ENV]['env_name']} environment")