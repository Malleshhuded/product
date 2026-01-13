#!/usr/bin/env python3
"""
AWS Lambda function for vector similarity search of products.
Accepts product name queries and returns the most similar products.
"""

import json
import mysql.connector
from mysql.connector import Error
import numpy as np
from sentence_transformers import SentenceTransformer
import os
import logging
from typing import List, Dict, Any, Tuple
import boto3
from botocore.exceptions import ClientError

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Global variables for model and database connection
model = None
db_connection = None
db_config = None

class VectorSearchLambda:
    """Lambda handler class for vector similarity search"""
    
    def __init__(self):
        """Initialize the Lambda handler"""
        self.model = None
        self.db_connection = None
        self.db_config = None
    
    def load_config(self):
        """Load configuration from environment variables and AWS Secrets Manager"""
        try:
            # Database configuration from environment variables
            self.db_config = {
                'host': os.getenv('DB_HOST', 'localhost'),
                'user': os.getenv('DB_USER', 'root'),
                'password': os.getenv('DB_PASSWORD', ''),
                'database': os.getenv('DB_NAME', 'product_search'),
                'charset': 'utf8mb4',
                'collation': 'utf8mb4_unicode_ci',
                'connect_timeout': 10,
                'autocommit': True
            }
            
            # Try to get credentials from AWS Secrets Manager if available
            secret_name = os.getenv('DB_SECRET_NAME')
            if secret_name:
                logger.info(f"Attempting to retrieve database credentials from Secrets Manager: {secret_name}")
                try:
                    session = boto3.session.Session()
                    client = session.client(service_name='secretsmanager')
                    
                    get_secret_value_response = client.get_secret_value(SecretId=secret_name)
                    secret = json.loads(get_secret_value_response['SecretString'])
                    
                    # Update db_config with secret values
                    self.db_config.update({
                        'host': secret.get('host', self.db_config['host']),
                        'user': secret.get('username', self.db_config['user']),
                        'password': secret.get('password', self.db_config['password']),
                        'database': secret.get('database', self.db_config['database'])
                    })
                    
                    logger.info("Successfully retrieved database credentials from Secrets Manager")
                    
                except ClientError as e:
                    logger.warning(f"Could not retrieve secret from Secrets Manager: {e}")
                    logger.info("Using environment variables for database configuration")
            
            logger.info("Configuration loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            raise
    
    def load_model(self):
        """Load the sentence transformer model"""
        try:
            model_name = os.getenv('MODEL_NAME', 'all-MiniLM-L6-v2')
            logger.info(f"Loading sentence transformer model: {model_name}")
            
            # Download model to /tmp directory for Lambda compatibility
            cache_dir = '/tmp/model_cache'
            os.makedirs(cache_dir, exist_ok=True)
            
            self.model = SentenceTransformer(model_name, cache_folder=cache_dir)
            embedding_dim = self.model.get_sentence_embedding_dimension()
            logger.info(f"Model loaded successfully. Embedding dimension: {embedding_dim}")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def connect_to_database(self):
        """Establish connection to MySQL database"""
        try:
            if not self.db_connection or not self.db_connection.is_connected():
                self.db_connection = mysql.connector.connect(**self.db_config)
                logger.info("Successfully connected to MySQL database")
            return True
            
        except Error as e:
            logger.error(f"Failed to connect to MySQL: {e}")
            return False
    
    def disconnect_from_database(self):
        """Close database connection"""
        try:
            if self.db_connection and self.db_connection.is_connected():
                self.db_connection.close()
                logger.info("MySQL connection closed")
        except Error as e:
            logger.error(f"Error closing database connection: {e}")
    
    def generate_query_embedding(self, query: str) -> List[float]:
        """
        Generate embedding for the search query
        
        Args:
            query: Search query string
            
        Returns:
            Query embedding vector
        """
        try:
            if not self.model:
                raise ValueError("Model not loaded")
            
            # Clean and preprocess query
            query = query.strip()
            if not query:
                raise ValueError("Empty query provided")
            
            # Generate embedding
            embedding = self.model.encode(query, convert_to_numpy=True)
            return embedding.tolist()
            
        except Exception as e:
            logger.error(f"Error generating query embedding: {e}")
            raise
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """
        Calculate cosine similarity between two vectors
        
        Args:
            vec1: First vector
            vec2: Second vector
            
        Returns:
            Cosine similarity score
        """
        try:
            # Convert to numpy arrays
            a = np.array(vec1)
            b = np.array(vec2)
            
            # Calculate cosine similarity
            dot_product = np.dot(a, b)
            norm_a = np.linalg.norm(a)
            norm_b = np.linalg.norm(b)
            
            if norm_a == 0 or norm_b == 0:
                return 0.0
            
            similarity = dot_product / (norm_a * norm_b)
            return float(similarity)
            
        except Exception as e:
            logger.error(f"Error calculating cosine similarity: {e}")
            return 0.0
    
    def search_similar_products(self, query_embedding: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar products using vector similarity
        
        Args:
            query_embedding: Query embedding vector
            limit: Maximum number of results to return
            
        Returns:
            List of similar products with similarity scores
        """
        try:
            if not self.connect_to_database():
                raise Exception("Failed to connect to database")
            
            cursor = self.db_connection.cursor(dictionary=True)
            
            # Fetch all products with vectors
            query = "SELECT product_id, product_name, vector FROM products_vectors"
            cursor.execute(query)
            products = cursor.fetchall()
            
            if not products:
                logger.warning("No products found in database")
                return []
            
            # Calculate similarity for each product
            similarities = []
            for product in products:
                try:
                    # Parse vector from JSON
                    product_vector = json.loads(product['vector'])
                    
                    # Calculate cosine similarity
                    similarity = self.cosine_similarity(query_embedding, product_vector)
                    
                    similarities.append({
                        'product_id': product['product_id'],
                        'product_name': product['product_name'],
                        'similarity_score': similarity
                    })
                    
                except Exception as e:
                    logger.warning(f"Error processing product {product['product_id']}: {e}")
                    continue
            
            # Sort by similarity score (descending) and take top results
            similarities.sort(key=lambda x: x['similarity_score'], reverse=True)
            top_results = similarities[:limit]
            
            logger.info(f"Found {len(top_results)} similar products")
            return top_results
            
        except Exception as e:
            logger.error(f"Error searching similar products: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
    
    def validate_request(self, event: Dict[str, Any]) -> Tuple[str, int]:
        """
        Validate the incoming request
        
        Args:
            event: Lambda event data
            
        Returns:
            Tuple of (query, limit)
        """
        try:
            # Extract query from request body
            if 'body' in event:
                body = json.loads(event['body'])
            else:
                body = event
            
            query = body.get('query', '').strip()
            if not query:
                raise ValueError("Query parameter is required")
            
            # Validate query length
            if len(query) > 255:
                raise ValueError("Query too long (max 255 characters)")
            
            # Extract limit with default value
            limit = body.get('limit', 5)
            try:
                limit = int(limit)
                if limit < 1 or limit > 50:
                    limit = 5  # Default to 5 if out of range
            except ValueError:
                limit = 5
            
            return query, limit
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in request body: {e}")
            raise ValueError("Invalid JSON in request body")
        except Exception as e:
            logger.error(f"Error validating request: {e}")
            raise
    
    def create_response(self, status_code: int, body: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create HTTP response for Lambda
        
        Args:
            status_code: HTTP status code
            body: Response body
            
        Returns:
            Lambda response dictionary
        """
        return {
            'statusCode': status_code,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST, OPTIONS'
            },
            'body': json.dumps(body)
        }
    
    def handle_request(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main request handler
        
        Args:
            event: Lambda event data
            
        Returns:
            Lambda response
        """
        try:
            # Initialize if not already done
            if not self.model:
                self.load_config()
                self.load_model()
            
            # Handle OPTIONS request for CORS
            if event.get('httpMethod') == 'OPTIONS':
                return self.create_response(200, {'message': 'CORS preflight'})
            
            # Validate request
            query, limit = self.validate_request(event)
            logger.info(f"Processing search query: '{query}' with limit: {limit}")
            
            # Generate query embedding
            query_embedding = self.generate_query_embedding(query)
            
            # Search for similar products
            results = self.search_similar_products(query_embedding, limit)
            
            # Format response
            response_body = {
                'query': query,
                'results': results,
                'total_results': len(results),
                'limit': limit
            }
            
            logger.info(f"Search completed successfully. Found {len(results)} results")
            return self.create_response(200, response_body)
            
        except ValueError as e:
            logger.error(f"Validation error: {e}")
            return self.create_response(400, {'error': str(e)})
            
        except Exception as e:
            logger.error(f"Internal server error: {e}")
            return self.create_response(500, {'error': 'Internal server error'})
        
        finally:
            self.disconnect_from_database()

# Global instance for Lambda reuse
search_handler = VectorSearchLambda()

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AWS Lambda handler function
    
    Args:
        event: Lambda event data
        context: Lambda context
        
    Returns:
        HTTP response dictionary
    """
    logger.info("Lambda function invoked")
    logger.info(f"Event: {json.dumps(event)}")
    
    return search_handler.handle_request(event)

# Local testing function
def test_locally():
    """Function for local testing"""
    # Test event
    test_event = {
        'body': json.dumps({
            'query': 'iPhone 14',
            'limit': 5
        })
    }
    
    # Mock context
    class MockContext:
        def __init__(self):
            self.function_name = 'search_products'
            self.function_version = '$LATEST'
            self.invoked_function_arn = 'arn:aws:lambda:us-east-1:123456789012:function:search_products'
            self.memory_limit_in_mb = 512
            self.aws_request_id = 'test-request-id'
            self.log_group_name = '/aws/lambda/search_products'
            self.log_stream_name = '2023/01/01/[$LATEST]test-stream'
            self.get_remaining_time_in_millis = lambda: 30000
    
    # Test the handler
    try:
        response = lambda_handler(test_event, MockContext())
        print("Response:")
        print(json.dumps(json.loads(response['body']), indent=2))
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # Run local test
    test_locally()
