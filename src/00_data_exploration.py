import pandas as pd

# Load datasets
orders = pd.read_csv("data/raw/orders.csv")
customers = pd.read_csv("data/raw/customers.csv")
stores = pd.read_csv("data/raw/stores.csv")
riders = pd.read_csv("data/raw/riders.csv")
experiment = pd.read_csv("data/raw/experiment_assignment.csv")
rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")

# Check dataset dimensions
print("Orders:", orders.shape)
print("Customers:", customers.shape)
print("Stores:", stores.shape)
print("Riders:", riders.shape)
print("Experiment:", experiment.shape)
print("Rider Cost:", rider_cost.shape)

# Display first five orders
print(orders.head())

# Check column names and data types
orders.info()

# Check missing values
print("\nMissing Values:")
print(orders.isnull().sum())

# Check duplicates
print("\nExact Duplicates:")
print(orders.duplicated().sum())

print("\nDuplicate Order IDs:")
print(orders["order_id"].duplicated().sum())

# Check unique cities
print("\nCities:")
print(orders["city"].value_counts())

# Check order statuses
print("\nOrder Status:")
print(orders["status"].value_counts())

# Check timestamp sources
print("\nSource Systems:")
print(orders["source_system"].value_counts())

# Check test orders
print("\nTest Orders:")
print(orders["is_test"].value_counts())

