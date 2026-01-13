# Vector Similarity Product Search System

A complete system for generating product embeddings and performing vector similarity search using AWS Lambda and MySQL. This system demonstrates semantic search capabilities with edge case handling for typos and similar product names.

## 🏗️ Project Structure

```
product/
├── README.md                    # This file
├── LICENSE                      # MIT License
├── requirements.txt             # Python dependencies
├── .gitignore                   # Git ignore file
├── generate_products.py        # Generate 500 fake products with edge cases
├── embed_products.py           # Generate embeddings and store in MySQL
├── lambda_handler.py           # AWS Lambda for vector similarity search
├── setup_database.py           # Database setup script
├── test_lambda.py              # Local Lambda testing script
├── database/
│   └── create_table.sql        # MySQL table creation script
├── terraform/                  # Optional: AWS infrastructure
│   ├── main.tf                 # Main Terraform configuration
│   ├── variables.tf            # Terraform variables
│   ├── outputs.tf              # Terraform outputs
│   ├── data.tf                 # Data sources and packaging
│   └── terraform.tfvars.example # Example variables file
└── data/
    └── products.csv           # Generated product data (created by script)
```

## 🚀 Features

- **Data Generation**: 500 fake products across electronics, fashion, and groceries
- **Edge Case Handling**: Similar product names and intentional typos
- **Vector Embeddings**: Using sentence-transformers for semantic similarity
- **AWS Lambda**: Serverless search API with vector similarity
- **MySQL Storage**: Efficient vector storage with JSON format
- **Terraform**: Infrastructure as Code (optional)
- **Local Testing**: Complete local development and testing setup
- **Error Handling**: Comprehensive error handling and validation
- **Security**: AWS Secrets Manager integration for credentials

## 📋 Components

### 1. Data Generation (`generate_products.py`)
- Generates 500 fake product names
- Categories: Electronics, Fashion, Groceries
- Edge cases included:
  - Similar names: "Apple iPhone 14 Pro" vs "Apple iPhone 14"
  - Typos: "Samzung Galaxy S21"

### 2. Vector Generation (`embed_products.py`)
- Uses sentence-transformers model
- Generates embeddings for all products
- Stores in MySQL `products_vectors` table

### 3. AWS Lambda (`lambda_handler.py`)
- Accepts product name queries
- Generates query embeddings
- Performs cosine similarity search
- Returns top 5 most similar products

### 4. MySQL Database
- Table: `products_vectors`
- Fields: `product_id`, `product_name`, `vector`
- Optimized indexes for performance

## 🛠️ Quick Start

### Prerequisites
- Python 3.8+
- MySQL 8.0+
- Git

### Local Setup (5 minutes)

1. **Clone and install dependencies:**
```bash
git clone <repository-url>
cd product
pip install -r requirements.txt
```

2. **Setup MySQL database:**
```bash
# Option 1: Use the setup script (recommended)
python setup_database.py

# Option 2: Manual setup
mysql -u root -p < database/create_table.sql
```

3. **Generate product data:**
```bash
python generate_products.py
```

4. **Generate embeddings and populate database:**
```bash
# Set database credentials
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=your_password
export DB_NAME=product_search

# Run embedding script
python embed_products.py
```

5. **Test the search functionality:**
```bash
python test_lambda.py
```

That's it! Your local vector similarity search system is now running.

### AWS Deployment

1. **Prerequisites:**
   - AWS CLI configured with appropriate permissions
   - Terraform installed
   - Existing VPC with private subnets

2. **Configure Terraform:**
```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your specific values
```

3. **Deploy infrastructure:**
```bash
terraform init
terraform plan
terraform apply
```

4. **Deploy Lambda function:**
```bash
# The Terraform script automatically packages and deploys the Lambda
# Check outputs for API Gateway URL
terraform output api_gateway_url
```

5. **Test the deployed API:**
```bash
# Test the API endpoint
curl -X POST https://your-api-gateway-url/search \
  -H "Content-Type: application/json" \
  -d '{"query": "iPhone 14", "limit": 5}'
```

## 📊 Vector Similarity Logic

The system uses **cosine similarity** to find semantically similar products:

1. **Embedding Generation**: Products converted to 384-dimensional vectors using `all-MiniLM-L6-v2` model
2. **Similarity Calculation**: Cosine similarity between query vector and stored vectors
3. **Ranking**: Products ranked by similarity score (0-1, where 1 is identical)
4. **Results**: Top 5 most similar products returned

## 🔧 Edge Case Handling

### Similar Product Names
- "Apple iPhone 14 Pro" vs "Apple iPhone 14"
- "Samsung Galaxy S21" vs "Samsung Galaxy S21+"
- Handled through semantic understanding of embeddings

### Typos and Variations
- "Samzung Galaxy S21" (intentional typo)
- "Nike Air Maxx" (extra character)
- Embeddings provide robustness to minor variations

### Category Diversity
- Electronics: Phones, laptops, accessories
- Fashion: Clothing, shoes, accessories
- Groceries: Food items, beverages, household

## 🚧 Limitations & Assumptions

### Limitations
- Embedding model size: Limited to available memory in Lambda
- MySQL JSON storage: Less efficient than specialized vector databases
- No real-time updates: Batch processing only
- Language support: English only

### Assumptions
- MySQL database accessible from Lambda
- Sufficient Lambda memory for embedding model (~512MB)
- Product names are in English
- No special character encoding issues

## 📈 Performance Considerations

### Optimization Strategies
- **Vector Indexing**: Consider MySQL 8.0+ JSON indexes
- **Batch Processing**: Process embeddings in batches
- **Caching**: Cache frequent queries in Lambda
- **Model Selection**: Balance accuracy vs. model size

### Scaling Options
- **Vector Database**: Replace MySQL with Pinecone/Weaviate for large scale
- **Model Upgrades**: Use larger models for better accuracy
- **Distributed Processing**: Multiple Lambda instances for load

## 🧪 Testing

### Local Testing
```bash
# Run comprehensive tests
python test_lambda.py

# Test specific functionality
python -c "
from lambda_handler import lambda_handler
event = {'body': '{"query": \"iPhone 14\", \"limit\": 3}'}
response = lambda_handler(event, None)
print(response['body'])
"
```

### Test Cases Covered
- **Basic Search**: iPhone, Samsung, Nike products
- **Edge Cases**: Typos ("Samzung"), similar names
- **Error Handling**: Empty queries, invalid JSON
- **Performance**: Multiple concurrent requests

### Expected Results
- Query "iPhone 14" → Returns Apple iPhone variants
- Query "Samzung Galaxy" → Returns Samsung Galaxy phones (typo handling)
- Query "Nike shoes" → Returns Nike footwear products

## 📈 Performance Metrics

### Local Performance
- **Embedding Generation**: ~2ms per product
- **Similarity Search**: ~50ms for 500 products
- **Memory Usage**: ~200MB (including model)
- **Database Query**: ~10ms per search

### AWS Lambda Performance
- **Cold Start**: ~3-5 seconds (model loading)
- **Warm Start**: ~100-200ms per request
- **Memory**: 512MB allocated
- **Timeout**: 30 seconds

## 🔧 Configuration

### Environment Variables
```bash
# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=product_search

# Lambda Configuration
MODEL_NAME=all-MiniLM-L6-v2
DB_SECRET_NAME=vector-product-search/db-credentials
```

### Database Configuration
```python
# In embed_products.py
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password',
    'database': 'product_search'
}
```

## 📝 API Usage

### Request Format
```json
{
  "query": "iPhone 14",
  "limit": 5
}
```

### Response Format
```json
{
  "query": "iPhone 14",
  "results": [
    {
      "product_id": 1,
      "product_name": "Apple iPhone 14 Pro",
      "similarity_score": 0.95
    },
    {
      "product_id": 2,
      "product_name": "Apple iPhone 14",
      "similarity_score": 0.92
    }
  ],
  "total_results": 2,
  "limit": 5
}
```

### Error Response
```json
{
  "error": "Query parameter is required"
}
```

## � Search Examples

### 1. Exact Product Search
**Request:** `{"query": "Apple iPhone 14 Pro"}`
**Results:** Returns iPhone 14 variants with high similarity scores

### 2. Brand Search
**Request:** `{"query": "Samsung"}`
**Results:** Returns all Samsung products (phones, TVs, etc.)

### 3. Category Search
**Request:** `{"query": "running shoes"}`
**Results:** Returns athletic footwear from various brands

### 4. Typo Handling
**Request:** `{"query": "Samzung Galaxy"}`
**Results:** Returns Samsung Galaxy products (handles typo)

### 5. Generic Search
**Request:** `{"query": "laptop"}`
**Results:** Returns various laptop computers

## 🚨 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   ```bash
   # Check MySQL service
   sudo systemctl status mysql
   
   # Test connection
   mysql -h localhost -u root -p
   ```

2. **Model Download Failed**
   ```bash
   # Check internet connection
   pip install sentence-transformers --upgrade
   
   # Clear model cache
   rm -rf ~/.cache/torch/sentence_transformers
   ```

3. **Lambda Timeout**
   - Increase timeout in Terraform variables
   - Optimize database queries
   - Use Lambda provisioned concurrency

4. **Memory Issues**
   - Increase Lambda memory allocation
   - Use smaller embedding model
   - Implement vector pagination

### Debug Mode
```bash
# Enable debug logging
export PYTHONPATH=.
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
from lambda_handler import lambda_handler
# Test with debug output
"
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Commit changes: `git commit -am 'Add new feature'`
4. Push to branch: `git push origin feature/new-feature`
5. Submit a pull request

### Development Guidelines
- Follow PEP 8 style guidelines
- Add comprehensive error handling
- Include unit tests for new features
- Update documentation

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Sentence Transformers](https://github.com/UKPLab/sentence-transformers) for embedding models
- [Hugging Face](https://huggingface.co/) for pre-trained models
- [MySQL](https://www.mysql.com/) for database storage
- [AWS Lambda](https://aws.amazon.com/lambda/) for serverless computing

---

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review existing GitHub issues
3. Create a new issue with detailed information

**Note**: This system is designed for demonstration and educational purposes. For production use, consider additional security, monitoring, and scaling features.
