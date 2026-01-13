#!/usr/bin/env python3
"""
Generate embeddings for products and store them in MySQL database.
Uses sentence-transformers for semantic embeddings.
"""

import csv
import json
import mysql.connector
from mysql.connector import Error
import numpy as np
from sentence_transformers import SentenceTransformer
import os
import time
from typing import List, Dict, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ProductEmbedder:
    """Class to handle product embedding generation and database storage"""
    
    def __init__(self, db_config: Dict):
        """
        Initialize the embedder with database configuration
        
        Args:
            db_config: Dictionary containing database connection parameters
        """
        self.db_config = db_config
        self.model = None
        self.connection = None
        
    def load_model(self, model_name: str = 'all-MiniLM-L6-v2'):
        """
        Load the sentence transformer model
        
        Args:
            model_name: Name of the sentence transformer model to use
        """
        logger.info(f"Loading sentence transformer model: {model_name}")
        try:
            self.model = SentenceTransformer(model_name)
            logger.info(f"Model loaded successfully. Embedding dimension: {self.model.get_sentence_embedding_dimension()}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def connect_to_database(self):
        """Establish connection to MySQL database"""
        try:
            self.connection = mysql.connector.connect(**self.db_config)
            if self.connection.is_connected():
                logger.info("Successfully connected to MySQL database")
                return True
        except Error as e:
            logger.error(f"Failed to connect to MySQL: {e}")
            return False
    
    def disconnect_from_database(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("MySQL connection closed")
    
    def load_products_from_csv(self, csv_file: str) -> List[Dict]:
        """
        Load products from CSV file
        
        Args:
            csv_file: Path to the CSV file containing products
            
        Returns:
            List of product dictionaries
        """
        products = []
        logger.info(f"Loading products from {csv_file}")
        
        try:
            with open(csv_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    products.append({
                        'product_id': int(row['product_id']),
                        'product_name': row['product_name'].strip()
                    })
            
            logger.info(f"Loaded {len(products)} products from CSV")
            return products
            
        except FileNotFoundError:
            logger.error(f"CSV file not found: {csv_file}")
            raise
        except Exception as e:
            logger.error(f"Error loading CSV: {e}")
            raise
    
    def generate_embeddings(self, product_names: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        Generate embeddings for a list of product names
        
        Args:
            product_names: List of product names
            batch_size: Number of products to process in each batch
            
        Returns:
            List of embedding vectors
        """
        if not self.model:
            raise ValueError("Model not loaded. Call load_model() first.")
        
        logger.info(f"Generating embeddings for {len(product_names)} products")
        embeddings = []
        
        # Process in batches to manage memory
        for i in range(0, len(product_names), batch_size):
            batch = product_names[i:i + batch_size]
            logger.info(f"Processing batch {i//batch_size + 1}/{(len(product_names) + batch_size - 1)//batch_size}")
            
            batch_embeddings = self.model.encode(
                batch,
                batch_size=batch_size,
                show_progress_bar=True,
                convert_to_numpy=True
            )
            
            embeddings.extend(batch_embeddings.tolist())
        
        logger.info(f"Generated {len(embeddings)} embeddings")
        return embeddings
    
    def create_table_if_not_exists(self):
        """Create the products_vectors table if it doesn't exist"""
        create_table_query = """
        CREATE TABLE IF NOT EXISTS products_vectors (
            product_id INT PRIMARY KEY,
            product_name VARCHAR(255) NOT NULL,
            vector JSON NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_product_name (product_name),
            INDEX idx_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(create_table_query)
            self.connection.commit()
            logger.info("Table products_vectors created or already exists")
        except Error as e:
            logger.error(f"Error creating table: {e}")
            raise
        finally:
            cursor.close()
    
    def insert_embeddings(self, products: List[Dict], embeddings: List[List[float]], batch_size: int = 100):
        """
        Insert products and their embeddings into the database
        
        Args:
            products: List of product dictionaries
            embeddings: List of embedding vectors
            batch_size: Number of records to insert in each batch
        """
        if len(products) != len(embeddings):
            raise ValueError("Number of products and embeddings must match")
        
        logger.info(f"Inserting {len(products)} products with embeddings into database")
        
        # Clear existing data
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM products_vectors")
            self.connection.commit()
            logger.info("Cleared existing data from products_vectors table")
        except Error as e:
            logger.error(f"Error clearing table: {e}")
            raise
        finally:
            cursor.close()
        
        # Insert data in batches
        successful_inserts = 0
        for i in range(0, len(products), batch_size):
            batch_products = products[i:i + batch_size]
            batch_embeddings = embeddings[i:i + batch_size]
            
            insert_query = """
            INSERT INTO products_vectors (product_id, product_name, vector)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE
            product_name = VALUES(product_name),
            vector = VALUES(vector),
            updated_at = CURRENT_TIMESTAMP
            """
            
            try:
                cursor = self.connection.cursor()
                
                # Prepare batch data
                batch_data = []
                for product, embedding in zip(batch_products, batch_embeddings):
                    # Convert numpy array to JSON-serializable list
                    vector_json = json.dumps(embedding)
                    batch_data.append((
                        product['product_id'],
                        product['product_name'],
                        vector_json
                    ))
                
                # Execute batch insert
                cursor.executemany(insert_query, batch_data)
                self.connection.commit()
                
                successful_inserts += len(batch_data)
                logger.info(f"Inserted batch {i//batch_size + 1}: {len(batch_data)} records")
                
            except Error as e:
                logger.error(f"Error inserting batch {i//batch_size + 1}: {e}")
                self.connection.rollback()
                raise
            finally:
                cursor.close()
        
        logger.info(f"Successfully inserted {successful_inserts} products with embeddings")
    
    def verify_insertion(self, expected_count: int):
        """Verify that the expected number of records were inserted"""
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM products_vectors")
            actual_count = cursor.fetchone()[0]
            
            if actual_count == expected_count:
                logger.info(f"Verification successful: {actual_count} records found")
            else:
                logger.warning(f"Verification warning: expected {expected_count}, found {actual_count}")
            
            # Show a sample record
            cursor.execute("SELECT product_id, product_name, JSON_LENGTH(vector) as vector_length FROM products_vectors LIMIT 5")
            samples = cursor.fetchall()
            logger.info("Sample records:")
            for sample in samples:
                logger.info(f"  ID: {sample[0]}, Name: {sample[1]}, Vector Length: {sample[2]}")
                
        except Error as e:
            logger.error(f"Error during verification: {e}")
        finally:
            cursor.close()
    
    def process_products(self, csv_file: str):
        """
        Complete process: load products, generate embeddings, and store in database
        
        Args:
            csv_file: Path to the CSV file containing products
        """
        start_time = time.time()
        
        try:
            # Connect to database
            if not self.connect_to_database():
                raise Exception("Failed to connect to database")
            
            # Load model
            self.load_model()
            
            # Create table if needed
            self.create_table_if_not_exists()
            
            # Load products
            products = self.load_products_from_csv(csv_file)
            product_names = [p['product_name'] for p in products]
            
            # Generate embeddings
            embeddings = self.generate_embeddings(product_names)
            
            # Store in database
            self.insert_embeddings(products, embeddings)
            
            # Verify insertion
            self.verify_insertion(len(products))
            
            end_time = time.time()
            logger.info(f"Process completed successfully in {end_time - start_time:.2f} seconds")
            
        except Exception as e:
            logger.error(f"Process failed: {e}")
            raise
        finally:
            self.disconnect_from_database()

def main():
    """Main function to run the embedding process"""
    # Database configuration - update with your credentials
    db_config = {
        'host': 'localhost',
        'user': 'root',
        'password': '',  # Update with your MySQL password
        'database': 'product_search',
        'charset': 'utf8mb4',
        'collation': 'utf8mb4_unicode_ci'
    }
    
    # Path to the products CSV file
    csv_file = 'data/products.csv'
    
    # Check if CSV file exists
    if not os.path.exists(csv_file):
        logger.error(f"CSV file not found: {csv_file}")
        logger.info("Please run generate_products.py first to create the CSV file")
        return
    
    # Create embedder and run process
    embedder = ProductEmbedder(db_config)
    
    try:
        embedder.process_products(csv_file)
        logger.info("Embedding process completed successfully!")
        
    except Exception as e:
        logger.error(f"Embedding process failed: {e}")
        logger.info("Please check your database configuration and try again")

if __name__ == "__main__":
    main()
