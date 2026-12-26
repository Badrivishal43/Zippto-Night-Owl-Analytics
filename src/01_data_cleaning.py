import pandas as pd

# Load datasets
orders = pd.read_csv("data/raw/orders.csv")
stores = pd.read_csv("data/raw/stores.csv")

# Check cities before cleaning
print("Before Cleaning:")
print(orders["city"].value_counts())

print("Unique Cities:", orders["city"].nunique())

# Create a store-to-city mapping
city_mapping = stores.set_index("store_id")["city"]

# Get correct city names using store IDs
correct_city = orders["store_id"].map(city_mapping)

# Check for unmatched store IDs
print("\nUnmatched Stores:", correct_city.isnull().sum())

# Count records requiring correction
print("Cities Corrected:", (orders["city"] != correct_city).sum())

# Standardize city names
orders["city"] = correct_city

# Verify results
print("\nAfter Cleaning:")
print(orders["city"].value_counts())

print("Unique Cities:", orders["city"].nunique())


city_mapping = stores.set_index("store_id")["city"]


correct_city = orders["store_id"].map(city_mapping)


# STEP 5 - Standardizing timestamps

print("\nSource Systems:")
print(orders["source_system"].value_counts())

# Identify UTC records
utc_mask = orders["source_system"] == "legacy_pos"

# Count UTC records before cleaning
print("\nTotal UTC Records:", utc_mask.sum())

# Create a new datetime column
orders["created_ist"] = pd.NaT

# Convert existing IST timestamps to datetime
orders.loc[~utc_mask, "created_ist"] = pd.to_datetime(
    orders.loc[~utc_mask, "created_at"],
    format="%Y-%m-%d %H:%M:%S"
)

# Convert UTC timestamps to IST
orders.loc[utc_mask, "created_ist"] = (
    pd.to_datetime(
        orders.loc[utc_mask, "created_at"],
        utc=True
    )
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

# Verify timestamp conversion
print("\nTimestamp Conversion:")
print(orders[["created_at", "created_ist",
              "source_system"]].head(10))

# Check missing timestamps
print("\nMissing Timestamps:",
      orders["created_ist"].isnull().sum())

# Check date range
print("\nStart Date:", orders["created_ist"].min())
print("End Date:", orders["created_ist"].max())


#removing duplicates

# STEP 6 - Duplicate Removal

print("\n--- DUPLICATE REMOVAL ---")

# Count rows before cleaning
before_duplicates = len(orders)

print("Rows Before:", before_duplicates)

# Identify duplicate order IDs
duplicate_count = orders["order_id"].duplicated().sum()

print("Duplicate Orders:", duplicate_count)

# Display sample duplicate records
duplicates = orders[
    orders.duplicated(subset="order_id", keep=False)
]

print("\nSample Duplicate Orders:")

print(duplicates[
    ["order_id", "city", "created_ist", "gmv", "status"]
].sort_values("order_id").head(10))

# Verify duplicates match after standardization
check = orders.drop(columns=["created_at", "source_system"])

assert check.drop_duplicates()["order_id"].is_unique, \
    "Conflicting duplicate orders found"

# Remove duplicate orders
orders = orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
).copy()

# Count rows after cleaning
after_duplicates = len(orders)

print("\nRows After:", after_duplicates)

print("Duplicates Removed:",
      before_duplicates - after_duplicates)

print("Remaining Duplicates:",
      orders["order_id"].duplicated().sum())



#removing test orders

# STEP 7 - Remove Test Orders

print("\n--- TEST ORDER REMOVAL ---")

# Count rows before removal
before_test = len(orders)

print("Rows Before:", before_test)

# Check test order distribution
print("\nTest Order Distribution:")
print(orders["is_test"].value_counts())

# Count test orders
test_count = orders["is_test"].sum()

print("\nTotal Test Orders:", test_count)

# Remove test orders
orders = orders[orders["is_test"] == False].copy()

# Count remaining rows
after_test = len(orders)

print("Rows After:", after_test)

print("Test Orders Removed:", before_test - after_test)

# Validate removal
print("Remaining Test Orders:", orders["is_test"].sum())

assert orders["is_test"].sum() == 0

#handling cancelled orders

# STEP 8 - Handle Cancelled Orders

print("\n--- CANCELLED ORDER REMOVAL ---")

# Count rows before removal
before_cancel = len(orders)

print("Rows Before:", before_cancel)

# Check order status distribution
print("\nOrder Status Distribution:")
print(orders["status"].value_counts())

# Count cancelled orders
cancelled_count = (orders["status"] == "CANCELLED").sum()

print("\nCancelled Orders:", cancelled_count)

# Remove cancelled orders
orders = orders[
    orders["status"] != "CANCELLED"
].copy()

# Count remaining rows
after_cancel = len(orders)

print("Rows After:", after_cancel)

print("Cancelled Orders Removed:",
      before_cancel - after_cancel)

# Verify remaining statuses
print("\nRemaining Order Status:")
print(orders["status"].value_counts())

# Validation
assert orders["status"].isin(
    ["DELIVERED", "REFUNDED"]
).all()


# STEP 9 - Refund Handling

print("\n--- REFUND HANDLING ---")

# Separate refund records
refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

# Keep delivered orders separately
orders = orders[
    orders["status"] == "DELIVERED"
].copy()

print("Delivered Orders:", len(orders))
print("Refund Records:", len(refunds))

# Validate refund records
assert refunds["order_id"].str.endswith("-R").all()
assert (refunds["gmv"] < 0).all()

# Extract original order ID
refunds["original_order_id"] = (
    refunds["order_id"].str.removesuffix("-R")
)

# Check unmatched refunds
unmatched_refunds = (
    ~refunds["original_order_id"].isin(orders["order_id"])
).sum()

print("Unmatched Refunds:", unmatched_refunds)

assert unmatched_refunds == 0

# Calculate refund amount per order
refund_mapping = (
    refunds.groupby("original_order_id")["gmv"]
    .sum()
    .abs()
)

# Map refunds to original orders
orders["refund_amount"] = (
    orders["order_id"].map(refund_mapping).fillna(0)
)

# Calculate Net GMV
orders["net_gmv"] = (
    orders["gmv"] - orders["refund_amount"]
).round(2)

# Validate refund totals
assert abs(
    orders["refund_amount"].sum() + refunds["gmv"].sum()
) < 0.01

print("Total GMV:", round(orders["gmv"].sum(), 2))

print("Total Refunds:",
      round(orders["refund_amount"].sum(), 2))

print("Total Net GMV:",
      round(orders["net_gmv"].sum(), 2))
