#!/usr/bin/env python3
"""
Generate 500 fake product names with edge cases for vector similarity testing.
Categories: Electronics, Fashion, Groceries
"""

import csv
import random
from faker import Faker
import os

# Initialize faker
fake = Faker()

def generate_electronics():
    """Generate electronics product names with edge cases"""
    base_products = [
        # Apple products (similar names)
        "Apple iPhone 14",
        "Apple iPhone 14 Pro", 
        "Apple iPhone 14 Pro Max",
        "Apple iPhone 13",
        "Apple iPhone 13 Pro",
        "Apple iPhone 13 Pro Max",
        "Apple iPhone 12",
        "Apple iPhone 12 Pro",
        "Apple iPhone 12 Pro Max",
        "Apple iPhone 11",
        "Apple iPhone SE",
        "Apple iPad Pro 12.9",
        "Apple iPad Pro 11",
        "Apple iPad Air",
        "Apple iPad Mini",
        "Apple MacBook Air M2",
        "Apple MacBook Pro 14",
        "Apple MacBook Pro 16",
        "Apple iMac 24",
        "Apple Mac Mini",
        "Apple AirPods Pro",
        "Apple AirPods 3",
        "Apple AirPods Max",
        "Apple Watch Series 8",
        "Apple Watch Ultra",
        "Apple Watch SE",
        
        # Samsung products (with typos)
        "Samsung Galaxy S23 Ultra",
        "Samzung Galaxy S23+",  # Typo
        "Samsung Galaxy S23",
        "Samsung Galaxy S22 Ultra",
        "Samsung Galaxy S22+", 
        "Samsung Galaxy S22",
        "Samsung Galaxy Z Fold 4",
        "Samsung Galaxy Z Flip 4",
        "Samsung Galaxy Tab S8",
        "Samsung Galaxy Book 3 Pro",
        "Samsung Galaxy Buds 2 Pro",
        "Samsung Galaxy Watch 5",
        "Samsung Galaxy Watch 5 Pro",
        "Samsung QLED 4K Smart TV 55",
        "Samsung QLED 4K Smart TV 65",
        "Samsung Neo QLED 8K Smart TV 75",
        
        # Other electronics
        "Sony PlayStation 5",
        "Sony PlayStation 5 Digital Edition",
        "Sony WH-1000XM4 Wireless Headphones",
        "Sony WH-1000XM5 Wireless Headphones",
        "Sony Alpha A7 IV Camera",
        "Sony Bravia XR 4K Smart TV",
        "Microsoft Xbox Series X",
        "Microsoft Xbox Series S", 
        "Microsoft Surface Pro 9",
        "Microsoft Surface Laptop 5",
        "Microsoft Surface Studio 2+",
        "Dell XPS 13 Laptop",
        "Dell XPS 15 Laptop",
        "Dell Alienware Aurora R15",
        "HP Spectre x360 14",
        "HP Envy 13 Laptop",
        "HP Omen 16 Gaming Laptop",
        "Lenovo ThinkPad X1 Carbon",
        "Lenovo Legion 5 Pro Gaming Laptop",
        "ASUS ROG Strix G15",
        "ASUS ZenBook Pro Duo 15",
        "LG OLED C1 55 Smart TV",
        "LG OLED G1 65 Smart TV",
        "Bose QuietComfort 45 Headphones",
        "Bose SoundLink Revolve Speaker",
        "JBL Flip 6 Portable Speaker",
        "JBL Charge 5 Portable Speaker",
        "GoPro Hero 11 Black",
        "DJI Mini 3 Pro Drone",
        "Canon EOS R6 Mark II",
        "Nikon Z9 Mirrorless Camera",
        "Garmin Forerunner 955 Smartwatch",
        "Fitbit Sense 2 Smartwatch",
        "Amazon Echo Dot 5th Gen",
        "Amazon Echo Show 8",
        "Amazon Fire TV Stick 4K Max",
        "Google Nest Hub Max",
        "Google Pixel 7 Pro",
        "Google Pixel 7",
        "Google Pixel 6a",
        "OnePlus 11 Pro",
        "OnePlus Nord 2T",
        "Xiaomi 13 Pro",
        "Xiaomi Redmi Note 11 Pro",
        "Oppo Find X5 Pro",
        "Vivo X80 Pro",
        "Huawei P50 Pro",
        "Nothing Phone 2",
        "Fairphone 5"
    ]
    
    # Add variations with typos and similar names
    variations = []
    for product in base_products:
        variations.append(product)
        
        # Add some typos
        if random.random() < 0.3:
            typo_product = product.replace("Samsung", "Samzung")
            if typo_product != product:
                variations.append(typo_product)
        
        # Add similar variations
        if "Pro" in product and random.random() < 0.5:
            base_version = product.replace(" Pro", "")
            variations.append(base_version)
        
        if "Max" in product and random.random() < 0.5:
            base_version = product.replace(" Max", "")
            variations.append(base_version)
    
    return variations

def generate_fashion():
    """Generate fashion product names"""
    base_products = [
        # Nike products
        "Nike Air Force 1 Low",
        "Nike Air Force 1 High", 
        "Nike Air Jordan 1 Retro",
        "Nike Air Jordan 1 Mid",
        "Nike Air Max 90",
        "Nike Air Max 270",
        "Nike Air Max 720",
        "Nike React Element 87",
        "Nike Zoom Pegasus 40",
        "Nike Vaporfly Next% 2",
        "Nike Dri-FIT Running Shirt",
        "Nike Pro Compression Shorts",
        "Nike Sportswear Hoodie",
        "Nike Windrunner Jacket",
        "Nike Backpack",
        
        # Adidas products
        "Adidas Ultraboost 22",
        "Adidas Ultraboost 21",
        "Adidas Stan Smith",
        "Adidas Superstar",
        "Adidas Gazelle",
        "Adidas Samba",
        "Adidas Forum Low",
        "Adidas NMD R1",
        "Adidas 4DFWD Running Shoes",
        "Adidas Terrex Agravic Trail Shoes",
        "Adidas Three-Stripes Hoodie",
        "Adidas Essentials Track Pants",
        "Adidas Climalite T-Shirt",
        "Adidas Backpack",
        
        # Other fashion brands
        "Levi's 501 Original Jeans",
        "Levi's 512 Slim Taper Jeans",
        "Levi's 550 Relaxed Fit Jeans",
        "Calvin Klein Boxer Briefs",
        "Calvin Klein Bralette",
        "Calvin Klein Denim Jacket",
        "Tommy Hilfiger Classic Fit Shirt",
        "Tommy Hilfiger Polo Shirt",
        "Tommy Hilfiger Chino Pants",
        "Ralph Lauren Oxford Shirt",
        "Ralph Lauren Polo Shirt",
        "Ralph Lauren Chinos",
        "Gap Hoodie",
        "Gap Straight Fit Jeans",
        "Gap T-Shirt",
        "H&M Basic T-Shirt",
        "H&M Skinny Jeans",
        "H&M Blazer",
        "Zara Oversized Blazer",
        "Zara High-Waisted Jeans",
        "Zara Midi Dress",
        "Uniqlo Ultra Light Down Jacket",
        "Uniqlo Heattech Thermal Shirt",
        "Uniqlo Airism T-Shirt",
        "Patagonia Better Sweater Fleece",
        "Patagonia Torrentshell Rain Jacket",
        "Patagonia Black Hole Duffel Bag",
        "The North Face Denali Fleece Jacket",
        "The North Face Nuptse Down Jacket",
        "The North Face Borealis Backpack",
        "Columbia Interchange Jacket",
        "Columbia Silver Ridge Convertible Pants",
        "Columbia Bugaboo Fleece",
        "Under Armour HeatGear T-Shirt",
        "Under Armour ColdGear Base Layer",
        "Under Armour Curry Flow 10",
        "Puma RS-X³ Sneakers",
        "Puma Suede Classic",
        "Puma T7 Track Jacket",
        "New Balance 574 Core",
        "New Balance 990v5",
        "New Balance Fresh Foam 1080v12",
        "Vans Old Skool",
        "Vans Authentic",
        "Vans Sk8-Hi",
        "Converse Chuck Taylor All Star",
        "Converse Chuck 70",
        "Converse Run Star Hike",
        "Dr. Martens 1460 Boots",
        "Dr. Martens Jadon Platform Boots",
        "Timberland 6-Inch Premium Boots",
        "Timberland Euro Hiker",
        "UGG Classic Short Boots",
        "UGG Ultra Mini Boots",
        "Hunter Original Tall Rain Boots",
        "Hunter Original Short Rain Boots",
        "Ray-Ban Aviator Sunglasses",
        "Ray-Ban Wayfarer Sunglasses",
        "Oakley Holbrook Sunglasses",
        "Oakley Gascan Sunglasses",
        "Fossil Grant Watch",
        "Fossil Machine Watch",
        "Daniel Wellington Classic Watch",
        "Michael Kors Fulton Watch",
        "Coach Tabby Shoulder Bag",
        "Coach Willis Tote Bag",
        "Kate Spade New York Sam Bag",
        "Longchamp Le Pliage Tote",
        "Tumi Alpha Bravo Backpack",
        "Herschel Little America Backpack",
        "Fjällräven Kånken Backpack"
    ]
    
    return base_products

def generate_groceries():
    """Generate grocery product names"""
    base_products = [
        # Fresh produce
        "Organic Bananas",
        "Organic Apples",
        "Organic Strawberries",
        "Organic Blueberries",
        "Organic Spinach",
        "Organic Kale",
        "Organic Carrots",
        "Organic Broccoli",
        "Organic Bell Peppers",
        "Organic Tomatoes",
        "Organic Avocados",
        "Organic Sweet Potatoes",
        "Organic Red Onions",
        "Organic Garlic",
        "Organic Lemons",
        "Organic Limes",
        "Organic Cucumbers",
        "Organic Celery",
        "Organic Mushrooms",
        "Organic Cauliflower",
        
        # Dairy and eggs
        "Organic Whole Milk",
        "Organic 2% Milk", 
        "Organic Skim Milk",
        "Organic Almond Milk",
        "Organic Soy Milk",
        "Organic Oat Milk",
        "Large Brown Eggs",
        "Organic Free-Range Eggs",
        "Greek Yogurt Plain",
        "Greek Yogurt Vanilla",
        "Greek Yogurt Strawberry",
        "Cheddar Cheese Block",
        "Mozzarella Cheese",
        "Parmesan Cheese",
        "Feta Cheese",
        "Blue Cheese",
        "Swiss Cheese",
        "Provolone Cheese",
        "Cream Cheese",
        "Sour Cream",
        "Heavy Cream",
        "Butter Salted",
        "Butter Unsalted",
        
        # Meat and seafood
        "Chicken Breast Boneless",
        "Chicken Thighs Boneless",
        "Ground Beef 85% Lean",
        "Ground Beef 93% Lean",
        "Beef Sirloin Steak",
        "Beef Ribeye Steak",
        "Pork Chops Boneless",
        "Pork Tenderloin",
        "Salmon Fillet Fresh",
        "Salmon Fillet Frozen",
        "Tuna Steak",
        "Shrimp Raw",
        "Scallops",
        "Cod Fillet",
        "Tilapia Fillet",
        "Bacon Thick Cut",
        "Sausage Italian",
        "Ham Sliced",
        "Turkey Breast Sliced",
        
        # Bakery and bread
        "Whole Wheat Bread",
        "White Bread",
        "Sourdough Bread",
        "Rye Bread",
        "Multigrain Bread",
        "Bagels Plain",
        "Bagels Everything",
        "English Muffins",
        "Croissants",
        "Ciabatta Bread",
        "Focaccia Bread",
        "Pita Bread",
        "Tortillas Flour",
        "Tortillas Corn",
        
        # Pantry staples
        "All-Purpose Flour",
        "Whole Wheat Flour",
        "White Sugar",
        "Brown Sugar",
        "Powdered Sugar",
        "Honey Pure",
        "Maple Syrup Pure",
        "Olive Oil Extra Virgin",
        "Vegetable Oil",
        "Coconut Oil",
        "Sea Salt",
        "Black Pepper Whole",
        "Garlic Powder",
        "Onion Powder",
        "Cinnamon Ground",
        "Cumin Ground",
        "Paprika",
        "Oregano Dried",
        "Basil Dried",
        "Thyme Dried",
        "Rosemary Dried",
        "Bay Leaves",
        "Vanilla Extract",
        "Baking Soda",
        "Baking Powder",
        "Yeast Active Dry",
        "Cocoa Powder Unsweetened",
        "Chocolate Chips Semi-Sweet",
        "Peanut Butter Creamy",
        "Peanut Butter Crunchy",
        "Jelly Strawberry",
        "Jelly Grape",
        "Jam Apricot",
        "Pasta Spaghetti",
        "Pasta Penne",
        "Pasta Fusilli",
        "Rice White Long Grain",
        "Rice Brown Long Grain",
        "Rice Jasmine",
        "Rice Basmati",
        "Quinoa White",
        "Quinoa Red",
        "Lentils Brown",
        "Lentils Red",
        "Black Beans Dry",
        "Kidney Beans Dry",
        "Chickpeas Dry",
        
        # Beverages
        "Orange Juice 100%",
        "Apple Juice 100%",
        "Cranberry Juice",
        "Grape Juice",
        "Coffee Grounds Medium Roast",
        "Coffee Grounds Dark Roast",
        "Coffee Beans Light Roast",
        "Green Tea Bags",
        "Black Tea Bags",
        "Herbal Tea Chamomile",
        "Bottled Water Spring",
        "Bottled Water Purified",
        "Sparkling Water Lemon",
        "Sparkling Water Lime",
        "Coconut Water",
        "Energy Drink Original",
        "Sports Drink Fruit Punch",
        
        # Frozen foods
        "Frozen Peas",
        "Frozen Corn", 
        "Frozen Mixed Vegetables",
        "Frozen Strawberries",
        "Frozen Blueberries",
        "Frozen Mango Chunks",
        "Frozen Pizza Pepperoni",
        "Frozen Pizza Cheese",
        "Ice Cream Vanilla",
        "Ice Cream Chocolate",
        "Frozen Yogurt",
        "Frozen Waffles",
        "Frozen Pancakes",
        "Frozen Burritos",
        "Frozen Dinners"
    ]
    
    return base_products

def add_edge_cases(products):
    """Add edge cases with typos and similar names"""
    edge_cases = []
    
    # Add some intentional typos
    typo_mappings = {
        "Nike": "Nkie",
        "Adidas": "Addidas", 
        "Samsung": "Samzung",
        "Apple": "Aple",
        "Sony": "Snoy",
        "Organic": "Orgnic",
        "Chicken": "Chiken",
        "Cheese": "Cheeze"
    }
    
    for product in products[:50]:  # Add typos to first 50 products
        if random.random() < 0.3:
            typo_product = product
            for correct, typo in typo_mappings.items():
                if correct in product:
                    typo_product = typo_product.replace(correct, typo)
                    break
            if typo_product != product:
                edge_cases.append(typo_product)
    
    # Add very similar product names
    similar_pairs = [
        ("Apple iPhone 14", "Apple iPhone 14 Pro"),
        ("Samsung Galaxy S23", "Samsung Galaxy S23+"),
        ("Nike Air Force 1", "Nike Air Force 1 Low"),
        ("Organic Bananas", "Organic Banana"),
        ("Chicken Breast", "Chicken Breasts"),
        ("Whole Wheat Bread", "Whole Wheat Loaf")
    ]
    
    for original, similar in similar_pairs:
        if original in products:
            edge_cases.append(similar)
    
    return edge_cases

def main():
    """Main function to generate products and save to CSV"""
    print("Generating 500 fake products...")
    
    # Generate products from each category
    electronics = generate_electronics()
    fashion = generate_fashion()
    groceries = generate_groceries()
    
    # Combine all products
    all_products = electronics + fashion + groceries
    
    # Add edge cases
    edge_cases = add_edge_cases(all_products)
    all_products.extend(edge_cases)
    
    # Shuffle and take exactly 500 products
    random.shuffle(all_products)
    products_500 = all_products[:500]
    
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    # Save to CSV
    output_file = 'data/products.csv'
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['product_id', 'product_name'])
        
        for i, product_name in enumerate(products_500, 1):
            writer.writerow([i, product_name])
    
    print(f"Generated {len(products_500)} products and saved to {output_file}")
    
    # Print some statistics
    print(f"\nProduct Statistics:")
    print(f"Total products: {len(products_500)}")
    print(f"Electronics: {len([p for p in products_500 if any(brand in p for brand in ['Apple', 'Samsung', 'Sony', 'Microsoft', 'Dell', 'HP', 'Lenovo', 'ASUS', 'LG', 'Bose', 'JBL', 'GoPro', 'DJI', 'Canon', 'Nikon', 'Garmin', 'Fitbit', 'Amazon', 'Google', 'OnePlus', 'Xiaomi', 'Oppo', 'Vivo', 'Huawei', 'Nothing'])])}")
    print(f"Fashion: {len([p for p in products_500 if any(brand in p for brand in ['Nike', 'Adidas', 'Levi', 'Calvin', 'Tommy', 'Ralph', 'Gap', 'H&M', 'Zara', 'Uniqlo', 'Patagonia', 'Columbia', 'Under Armour', 'Puma', 'New Balance', 'Vans', 'Converse', 'Dr. Martens', 'Timberland', 'UGG', 'Hunter', 'Ray-Ban', 'Oakley', 'Fossil', 'Daniel', 'Michael', 'Coach', 'Kate', 'Longchamp', 'Tumi', 'Herschel', 'Fjällräven'])])}")
    print(f"Groceries: {len([p for p in products_500 if any(keyword in p.lower() for keyword in ['organic', 'milk', 'cheese', 'bread', 'rice', 'pasta', 'frozen', 'fresh', 'juice', 'coffee', 'tea', 'water', 'chicken', 'beef', 'pork', 'fish', 'vegetable', 'fruit'])])}")
    
    # Show some examples
    print(f"\nSample products:")
    for i, product in enumerate(products_500[:10], 1):
        print(f"{i}. {product}")
    
    # Show some edge cases
    print(f"\nEdge case examples:")
    edge_case_examples = [p for p in products_500 if any(typo in p for typo in ['Nkie', 'Addidas', 'Samzung', 'Aple', 'Snoy', 'Orgnic', 'Chiken', 'Cheeze'])]
    for i, product in enumerate(edge_case_examples[:5], 1):
        print(f"{i}. {product}")

if __name__ == "__main__":
    main()
