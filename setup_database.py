#!/usr/bin/env python3
"""
Setup script to initialize the MySQL database and create the required tables.
This script handles database connection and table creation.
"""

import mysql.connector
from mysql.connector import Error
import os
import sys
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_database_config():
    """Get database configuration from environment variables or defaults"""
    return {
        'host': os.getenv('DB_HOST', 'localhost'),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'charset': 'utf8mb4',
        'collation': 'utf8mb4_unicode_ci'
    }

def create_database(connection, db_name):
    """Create the database if it doesn't exist"""
    try:
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        logger.info(f"Database '{db_name}' created or already exists")
        cursor.close()
        return True
    except Error as e:
        logger.error(f"Error creating database: {e}")
        return False

def execute_sql_file(connection, sql_file_path):
    """Execute SQL commands from a file"""
    try:
        with open(sql_file_path, 'r', encoding='utf-8') as file:
            sql_content = file.read()
        
        cursor = connection.cursor()
        
        # Split SQL content by semicolons and execute each statement
        statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
        
        for statement in statements:
            if statement:
                logger.info(f"Executing: {statement[:100]}...")
                cursor.execute(statement)
        
        connection.commit()
        cursor.close()
        
        logger.info(f"SQL file '{sql_file_path}' executed successfully")
        return True
        
    except FileNotFoundError:
        logger.error(f"SQL file not found: {sql_file_path}")
        return False
    except Error as e:
        logger.error(f"Error executing SQL file: {e}")
        return False

def verify_setup(connection, db_name):
    """Verify that the database and tables were created correctly"""
    try:
        cursor = connection.cursor()
        
        # Switch to the database
        cursor.execute(f"USE {db_name}")
        
        # Check if table exists
        cursor.execute("SHOW TABLES LIKE 'products_vectors'")
        table_exists = cursor.fetchone()
        
        if table_exists:
            logger.info("✓ Table 'products_vectors' exists")
            
            # Check table structure
            cursor.execute("DESCRIBE products_vectors")
            columns = cursor.fetchall()
            logger.info(f"✓ Table has {len(columns)} columns:")
            for column in columns:
                logger.info(f"  - {column[0]} ({column[1]})")
            
            # Check if table is empty
            cursor.execute("SELECT COUNT(*) FROM products_vectors")
            count = cursor.fetchone()[0]
            logger.info(f"✓ Table contains {count} records")
            
            return True
        else:
            logger.error("✗ Table 'products_vectors' does not exist")
            return False
            
    except Error as e:
        logger.error(f"Error verifying setup: {e}")
        return False
    finally:
        cursor.close()

def main():
    """Main setup function"""
    logger.info("Starting database setup...")
    
    # Get database configuration
    db_config = get_database_config()
    db_name = 'product_search'
    
    # Check if SQL file exists
    sql_file = 'database/create_table.sql'
    if not os.path.exists(sql_file):
        logger.error(f"SQL file not found: {sql_file}")
        logger.info("Please make sure you're running this script from the project root directory")
        sys.exit(1)
    
    # Connect to MySQL (without specifying database first)
    try:
        logger.info(f"Connecting to MySQL at {db_config['host']}...")
        connection = mysql.connector.connect(**db_config)
        
        if connection.is_connected():
            logger.info("Successfully connected to MySQL")
            
            # Create database
            if not create_database(connection, db_name):
                logger.error("Failed to create database")
                sys.exit(1)
            
            # Add database to config for subsequent operations
            db_config['database'] = db_name
            
            # Reconnect with database specified
            connection.close()
            connection = mysql.connector.connect(**db_config)
            
            # Execute SQL file
            logger.info(f"Executing SQL file: {sql_file}")
            if not execute_sql_file(connection, sql_file):
                logger.error("Failed to execute SQL file")
                sys.exit(1)
            
            # Verify setup
            logger.info("Verifying database setup...")
            if verify_setup(connection, db_name):
                logger.info("✓ Database setup completed successfully!")
                logger.info(f"Database '{db_name}' is ready for use")
            else:
                logger.error("✗ Database setup verification failed")
                sys.exit(1)
            
        else:
            logger.error("Failed to connect to MySQL")
            sys.exit(1)
            
    except Error as e:
        logger.error(f"MySQL connection error: {e}")
        logger.info("Please check your database configuration:")
        logger.info(f"  Host: {db_config['host']}")
        logger.info(f"  User: {db_config['user']}")
        logger.info(f"  Password: {'*' * len(db_config['password']) if db_config['password'] else '(empty)'}")
        sys.exit(1)
        
    finally:
        if connection and connection.is_connected():
            connection.close()
            logger.info("MySQL connection closed")

def print_usage():
    """Print usage instructions"""
    print("Database Setup Script")
    print("=" * 50)
    print()
    print("This script sets up the MySQL database for the vector similarity search system.")
    print()
    print("Prerequisites:")
    print("- MySQL 8.0+ installed and running")
    print("- User with CREATE DATABASE privileges")
    print()
    print("Configuration:")
    print("Set environment variables or use defaults:")
    print("  DB_HOST (default: localhost)")
    print("  DB_USER (default: root)")
    print("  DB_PASSWORD (default: empty)")
    print()
    print("Example:")
    print("  export DB_HOST=localhost")
    print("  export DB_USER=root")
    print("  export DB_PASSWORD=your_password")
    print("  python setup_database.py")
    print()
    print("Or run with defaults:")
    print("  python setup_database.py")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help']:
        print_usage()
    else:
        main()
