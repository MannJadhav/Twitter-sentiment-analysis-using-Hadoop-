import happybase
import time

def setup_hbase():
    """Setup HBase table for the sentiment analysis pipeline"""

    try:
        # Connect to HBase
        print("Connecting to HBase...")
        connection = happybase.Connection('localhost', 9090)

        # Create table if it doesn't exist
        table_name = 'twitter_sentiment'

        # Check if table exists
        existing_tables = connection.tables()
        print(f"Existing tables: {existing_tables}")

        if table_name.encode() not in existing_tables:
            print(f"Creating table: {table_name}")
            # Define column families
            families = {
                'meta': dict(),      # For metadata like timestamp
                'text': dict(),      # For original and cleaned text
                'analysis': dict()   # For sentiment analysis results
            }
            connection.create_table(table_name, families)
            print(f"Table '{table_name}' created successfully!")
        else:
            print(f"Table '{table_name}' already exists.")

        # Test connection by listing tables
        tables = connection.tables()
        print(f"Available tables: {[t.decode() for t in tables]}")

        connection.close()
        return True

    except Exception as e:
        print(f"Error setting up HBase: {e}")
        return False

if __name__ == "__main__":
    print("Setting up HBase...")
    success = setup_hbase()
    if success:
        print("✅ HBase setup completed successfully!")
    else:
        print("❌ HBase setup failed!")
