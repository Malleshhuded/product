-- MySQL database creation script for vector similarity product search
-- This script creates the necessary database and table structure

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS product_search 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Use the product_search database
USE product_search;

-- Drop table if it exists (for clean re-creation)
DROP TABLE IF EXISTS products_vectors;

-- Create products_vectors table
CREATE TABLE products_vectors (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    vector JSON NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- Add indexes for better performance
    INDEX idx_product_name (product_name),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Add a generated column for vector length (optional, for validation)
ALTER TABLE products_vectors 
ADD COLUMN vector_length INT GENERATED ALWAYS AS (JSON_LENGTH(vector)) STORED,
ADD INDEX idx_vector_length (vector_length);

-- Create a view for easier querying (optional)
CREATE OR REPLACE VIEW product_summary AS
SELECT 
    product_id,
    product_name,
    vector_length,
    created_at,
    updated_at
FROM products_vectors;

-- Insert sample data for testing (optional)
-- This will be replaced by the embed_products.py script

-- Grant permissions (adjust username and password as needed)
-- CREATE USER IF NOT EXISTS 'product_user'@'%' IDENTIFIED BY 'your_password';
-- GRANT SELECT, INSERT, UPDATE, DELETE ON product_search.* TO 'product_user'@'%';
-- FLUSH PRIVILEGES;

-- Create stored procedure for similarity search (optional, can be used by Lambda)
DELIMITER //

CREATE PROCEDURE SearchSimilarProducts(
    IN search_query VARCHAR(255),
    IN limit_count INT DEFAULT 5
)
BEGIN
    -- This is a placeholder for similarity search
    -- In practice, the similarity calculation will be done in Python/Lambda
    SELECT 
        product_id,
        product_name,
        -- Placeholder similarity score (will be calculated in Python)
        0.0 AS similarity_score
    FROM products_vectors 
    WHERE product_name LIKE CONCAT('%', search_query, '%')
    ORDER BY product_name
    LIMIT limit_count;
END //

DELIMITER ;

-- Create function to calculate cosine similarity (optional, for MySQL-based calculation)
DELIMITER //

CREATE FUNCTION COSINE_SIMILARITY(vec1 JSON, vec2 JSON) 
RETURNS DECIMAL(10,8)
READS SQL DATA
DETERMINISTIC
BEGIN
    DECLARE dot_product DECIMAL(20,10) DEFAULT 0;
    DECLARE norm1 DECIMAL(20,10) DEFAULT 0;
    DECLARE norm2 DECIMAL(20,10) DEFAULT 0;
    DECLARE i INT DEFAULT 0;
    DECLARE val1 DECIMAL(10,6);
    DECLARE val2 DECIMAL(10,6);
    DECLARE vec1_length INT;
    DECLARE vec2_length INT;
    
    -- Get vector lengths
    SET vec1_length = JSON_LENGTH(vec1);
    SET vec2_length = JSON_LENGTH(vec2);
    
    -- Vectors must have same length
    IF vec1_length != vec2_length THEN
        RETURN 0;
    END IF;
    
    -- Calculate dot product and norms
    WHILE i < vec1_length DO
        SET val1 = JSON_UNQUOTE(JSON_EXTRACT(vec1, CONCAT('$[', i, ']')));
        SET val2 = JSON_UNQUOTE(JSON_EXTRACT(vec2, CONCAT('$[', i, ']')));
        
        SET dot_product = dot_product + (val1 * val2);
        SET norm1 = norm1 + (val1 * val1);
        SET norm2 = norm2 + (val2 * val2);
        
        SET i = i + 1;
    END WHILE;
    
    -- Calculate cosine similarity
    IF norm1 = 0 OR norm2 = 0 THEN
        RETURN 0;
    ELSE
        RETURN dot_product / (SQRT(norm1) * SQRT(norm2));
    END IF;
END //

DELIMITER ;

-- Create trigger for validation (optional)
DELIMITER //

CREATE TRIGGER validate_vector_before_insert
BEFORE INSERT ON products_vectors
FOR EACH ROW
BEGIN
    DECLARE vec_length INT;
    
    -- Check if vector is valid JSON array
    IF JSON_VALID(NEW.vector) = 0 THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Vector must be valid JSON';
    END IF;
    
    -- Check if vector is an array
    SET vec_length = JSON_LENGTH(NEW.vector);
    IF vec_length IS NULL THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Vector must be a JSON array';
    END IF;
    
    -- Check vector length (should be consistent, e.g., 384 for sentence-transformers)
    IF vec_length != 384 THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = CONCAT('Vector length must be 384, got ', vec_length);
    END IF;
END //

DELIMITER ;

-- Create trigger for validation on update (optional)
DELIMITER //

CREATE TRIGGER validate_vector_before_update
BEFORE UPDATE ON products_vectors
FOR EACH ROW
BEGIN
    DECLARE vec_length INT;
    
    -- Check if vector is valid JSON array
    IF JSON_VALID(NEW.vector) = 0 THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Vector must be valid JSON';
    END IF;
    
    -- Check if vector is an array
    SET vec_length = JSON_LENGTH(NEW.vector);
    IF vec_length IS NULL THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Vector must be a JSON array';
    END IF;
    
    -- Check vector length (should be consistent, e.g., 384 for sentence-transformers)
    IF vec_length != 384 THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = CONCAT('Vector length must be 384, got ', vec_length);
    END IF;
END //

DELIMITER ;

-- Show table structure
DESCRIBE products_vectors;

-- Show created indexes
SHOW INDEX FROM products_vectors;

-- Display success message
SELECT 'Database and table created successfully!' AS status;
