#!/usr/bin/env python3
"""
Test script for the Lambda function locally.
This script simulates API Gateway events and tests the Lambda handler.
"""

import json
import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lambda_handler import lambda_handler

class MockContext:
    """Mock AWS Lambda context for local testing"""
    def __init__(self):
        self.function_name = 'search_products'
        self.function_version = '$LATEST'
        self.invoked_function_arn = 'arn:aws:lambda:us-east-1:123456789012:function:search_products'
        self.memory_limit_in_mb = 512
        self.aws_request_id = 'test-request-id-12345'
        self.log_group_name = '/aws/lambda/search_products'
        self.log_stream_name = '2023/01/01/[$LATEST]test-stream'
    
    def get_remaining_time_in_millis(self):
        return 30000

def create_test_event(query: str, limit: int = 5) -> dict:
    """Create a test event similar to API Gateway"""
    return {
        'body': json.dumps({
            'query': query,
            'limit': limit
        }),
        'httpMethod': 'POST',
        'path': '/search',
        'headers': {
            'Content-Type': 'application/json'
        }
    }

def test_search_queries():
    """Test various search queries"""
    test_cases = [
        {
            'query': 'iPhone 14',
            'description': 'Search for iPhone 14 (should find similar Apple products)'
        },
        {
            'query': 'Samsung Galaxy',
            'description': 'Search for Samsung Galaxy (should find Samsung phones)'
        },
        {
            'query': 'Nike shoes',
            'description': 'Search for Nike shoes (should find Nike footwear)'
        },
        {
            'query': 'organic bananas',
            'description': 'Search for organic bananas (should find organic produce)'
        },
        {
            'query': 'Samzung Galaxy',  # Intentional typo
            'description': 'Search with typo (should still find Samsung products)'
        },
        {
            'query': 'laptop computer',
            'description': 'Search for laptop (should find various computers)'
        },
        {
            'query': 'running shoes',
            'description': 'Search for running shoes (should find athletic footwear)'
        },
        {
            'query': 'fresh vegetables',
            'description': 'Search for vegetables (should find produce)'
        }
    ]
    
    context = MockContext()
    
    print("=" * 80)
    print("VECTOR SIMILARITY PRODUCT SEARCH - LOCAL TESTING")
    print("=" * 80)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\nTest {i}: {test_case['description']}")
        print(f"Query: '{test_case['query']}'")
        print("-" * 60)
        
        try:
            event = create_test_event(test_case['query'])
            response = lambda_handler(event, context)
            
            # Parse response
            response_body = json.loads(response['body'])
            
            print(f"Status Code: {response['statusCode']}")
            print(f"Total Results: {response_body.get('total_results', 0)}")
            
            if response_body.get('results'):
                print("\nTop Results:")
                for j, result in enumerate(response_body['results'][:3], 1):
                    print(f"  {j}. {result['product_name']}")
                    print(f"     Similarity: {result['similarity_score']:.4f}")
            else:
                print("No results found")
                
        except Exception as e:
            print(f"Error: {e}")
        
        print()

def test_edge_cases():
    """Test edge cases and error conditions"""
    print("=" * 80)
    print("EDGE CASE TESTING")
    print("=" * 80)
    
    context = MockContext()
    
    edge_cases = [
        {
            'event': {'body': json.dumps({'query': ''})},
            'description': 'Empty query'
        },
        {
            'event': {'body': json.dumps({})},
            'description': 'Missing query parameter'
        },
        {
            'event': {'body': 'invalid json'},
            'description': 'Invalid JSON'
        },
        {
            'event': {'body': json.dumps({'query': 'test', 'limit': 'invalid'})},
            'description': 'Invalid limit parameter'
        },
        {
            'event': {'body': json.dumps({'query': 'x' * 300})},  # Very long query
            'description': 'Query too long'
        }
    ]
    
    for i, test_case in enumerate(edge_cases, 1):
        print(f"\nEdge Case {i}: {test_case['description']}")
        print("-" * 40)
        
        try:
            response = lambda_handler(test_case['event'], context)
            response_body = json.loads(response['body'])
            
            print(f"Status Code: {response['statusCode']}")
            if 'error' in response_body:
                print(f"Error Message: {response_body['error']}")
            else:
                print("Response:", response_body)
                
        except Exception as e:
            print(f"Unexpected Error: {e}")

def test_performance():
    """Test performance with multiple requests"""
    print("=" * 80)
    print("PERFORMANCE TESTING")
    print("=" * 80)
    
    import time
    
    queries = ['iPhone', 'Samsung', 'Nike', 'organic', 'laptop']
    context = MockContext()
    
    total_time = 0
    successful_requests = 0
    
    for i, query in enumerate(queries, 1):
        print(f"\nRequest {i}: '{query}'")
        
        try:
            start_time = time.time()
            event = create_test_event(query)
            response = lambda_handler(event, context)
            end_time = time.time()
            
            request_time = end_time - start_time
            total_time += request_time
            successful_requests += 1
            
            response_body = json.loads(response['body'])
            print(f"Response Time: {request_time:.3f}s")
            print(f"Status Code: {response['statusCode']}")
            print(f"Results: {response_body.get('total_results', 0)}")
            
        except Exception as e:
            print(f"Error: {e}")
    
    if successful_requests > 0:
        avg_time = total_time / successful_requests
        print(f"\nPerformance Summary:")
        print(f"Total Requests: {successful_requests}")
        print(f"Total Time: {total_time:.3f}s")
        print(f"Average Time: {avg_time:.3f}s")

def main():
    """Main test function"""
    print("Starting local Lambda testing...")
    print("Note: Make sure your MySQL database is running and accessible.")
    print("Update database configuration in lambda_handler.py or set environment variables.\n")
    
    # Check if database configuration is set
    if not os.getenv('DB_HOST') and not hasattr(lambda_handler, '_db_configured'):
        print("WARNING: Database configuration not found.")
        print("Please set environment variables or update the script.")
        print("Required variables: DB_HOST, DB_USER, DB_PASSWORD, DB_NAME")
        print("\nTo set environment variables:")
        print("export DB_HOST=localhost")
        print("export DB_USER=root")
        print("export DB_PASSWORD=your_password")
        print("export DB_NAME=product_search")
        print("\nContinuing with tests (may fail if database is not accessible)...\n")
    
    try:
        # Run tests
        test_search_queries()
        test_edge_cases()
        test_performance()
        
        print("=" * 80)
        print("TESTING COMPLETED")
        print("=" * 80)
        
    except KeyboardInterrupt:
        print("\nTesting interrupted by user")
    except Exception as e:
        print(f"\nUnexpected error during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
