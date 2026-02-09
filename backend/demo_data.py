"""Demo data generator for DataSage Enterprise."""
import sqlite3
import random
from datetime import datetime, timedelta
import os


def create_demo_database(db_path: str = "demo_data.db"):
    """Create a demo SQLite database with sample data."""
    
    # Remove existing database
    if os.path.exists(db_path):
        os.remove(db_path)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create employees table
    cursor.execute("""
        CREATE TABLE employees (
            employee_id INTEGER PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            department TEXT NOT NULL,
            position TEXT NOT NULL,
            salary REAL NOT NULL,
            hire_date DATE NOT NULL,
            manager_id INTEGER,
            is_active BOOLEAN DEFAULT 1
        )
    """)
    
    # Create departments table
    cursor.execute("""
        CREATE TABLE departments (
            department_id INTEGER PRIMARY KEY,
            department_name TEXT UNIQUE NOT NULL,
            location TEXT,
            budget REAL,
            head_count INTEGER
        )
    """)
    
    # Create sales table
    cursor.execute("""
        CREATE TABLE sales (
            sale_id INTEGER PRIMARY KEY,
            employee_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            customer_id INTEGER NOT NULL,
            sale_date DATE NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_amount REAL NOT NULL,
            region TEXT NOT NULL
        )
    """)
    
    # Create products table
    cursor.execute("""
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            unit_cost REAL NOT NULL,
            unit_price REAL NOT NULL,
            stock_quantity INTEGER DEFAULT 0
        )
    """)
    
    # Create customers table
    cursor.execute("""
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            company_name TEXT,
            contact_name TEXT,
            email TEXT,
            phone TEXT,
            city TEXT,
            country TEXT,
            customer_since DATE
        )
    """)
    
    # Insert departments
    departments = [
        (1, "Engineering", "Building A", 5000000, 50),
        (2, "Sales", "Building B", 3000000, 30),
        (3, "Marketing", "Building B", 1500000, 15),
        (4, "HR", "Building A", 800000, 10),
        (5, "Finance", "Building C", 1200000, 12),
        (6, "Operations", "Building C", 2000000, 25),
        (7, "Customer Support", "Building D", 1000000, 20),
        (8, "Research", "Building A", 2500000, 18)
    ]
    cursor.executemany(
        "INSERT INTO departments VALUES (?,?,?,?,?)",
        departments
    )
    
    # Generate employees
    first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", 
                   "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
                   "Thomas", "Sarah", "Charles", "Karen", "Christopher", "Nancy", "Daniel", "Lisa"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
                  "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas"]
    dept_list = ["Engineering", "Sales", "Marketing", "HR", "Finance", "Operations", "Customer Support", "Research"]
    positions = {
        "Engineering": ["Software Engineer", "Senior Engineer", "Tech Lead", "Engineering Manager", "DevOps Engineer", "QA Engineer"],
        "Sales": ["Sales Representative", "Account Executive", "Sales Manager", "Regional Director"],
        "Marketing": ["Marketing Specialist", "Content Manager", "Marketing Manager", "Digital Marketer"],
        "HR": ["HR Specialist", "Recruiter", "HR Manager", "Talent Acquisition"],
        "Finance": ["Financial Analyst", "Accountant", "Finance Manager", "Controller"],
        "Operations": ["Operations Analyst", "Operations Manager", "Process Engineer"],
        "Customer Support": ["Support Specialist", "Support Lead", "Customer Success Manager"],
        "Research": ["Research Scientist", "Data Scientist", "Research Manager", "ML Engineer"]
    }
    
    employees_data = []
    for i in range(1, 201):
        first = random.choice(first_names)
        last = random.choice(last_names)
        dept = random.choice(dept_list)
        pos = random.choice(positions[dept])
        
        # Salary based on position
        base_salary = {
            "Engineer": (70000, 120000),
            "Senior": (100000, 160000),
            "Manager": (120000, 200000),
            "Director": (150000, 250000),
            "Specialist": (50000, 90000),
            "Analyst": (60000, 110000),
            "Scientist": (90000, 180000)
        }
        
        salary_range = (60000, 100000)
        for key, range_val in base_salary.items():
            if key in pos:
                salary_range = range_val
                break
        
        salary = round(random.uniform(salary_range[0], salary_range[1]), 2)
        hire_date = datetime(2018, 1, 1) + timedelta(days=random.randint(0, 2000))
        manager_id = random.randint(1, 20) if i > 20 else None
        
        employees_data.append((
            i, first, last, f"{first.lower()}.{last.lower()}{i}@company.com",
            dept, pos, salary, hire_date.strftime("%Y-%m-%d"),
            manager_id, 1
        ))
    
    cursor.executemany(
        """INSERT INTO employees 
           (employee_id, first_name, last_name, email, department, position, salary, hire_date, manager_id, is_active) 
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        employees_data
    )
    
    # Generate products
    categories = ["Electronics", "Furniture", "Office Supplies", "Software", "Services"]
    product_names = {
        "Electronics": ["Laptop Pro", "Desktop Elite", "Monitor 4K", "Wireless Mouse", "Mechanical Keyboard", 
                        "Webcam HD", "Headset Pro", "Docking Station", "SSD 1TB", "RAM 32GB"],
        "Furniture": ["Ergonomic Chair", "Standing Desk", "Conference Table", "Filing Cabinet", "Bookshelf",
                      "Office Sofa", "Reception Desk", "Storage Unit"],
        "Office Supplies": ["Printer Paper", "Ink Cartridges", "Notebooks", "Pens Set", "Stapler",
                           "Whiteboard", "Markers", "Desk Organizer"],
        "Software": ["CRM License", "ERP Module", "Security Suite", "Cloud Storage", "Analytics Platform",
                    "Project Management", "Communication Tool"],
        "Services": ["Consulting Hours", "Support Contract", "Training Session", "Maintenance Plan", 
                    "Cloud Hosting", "Data Migration"]
    }
    
    products_data = []
    product_id = 1
    for category in categories:
        for product_name in product_names[category]:
            unit_cost = round(random.uniform(50, 2000), 2)
            margin = random.uniform(0.2, 0.5)
            unit_price = round(unit_cost * (1 + margin), 2)
            stock = random.randint(0, 1000)
            
            products_data.append((
                product_id, product_name, category, unit_cost, unit_price, stock
            ))
            product_id += 1
    
    cursor.executemany(
        "INSERT INTO products VALUES (?,?,?,?,?,?)",
        products_data
    )
    
    # Generate customers
    companies = ["TechCorp", "Global Industries", "Smart Solutions", "Digital Dynamics", "Future Systems",
                 "Innovation Labs", "Data Driven Inc", "Cloud First Co", "Agile Partners", "NextGen Tech"]
    cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia", "San Antonio",
              "San Diego", "Dallas", "San Jose", "Austin", "Jacksonville", "Fort Worth", "Columbus"]
    countries = ["USA", "Canada", "UK", "Germany", "France", "Australia", "Japan", "Singapore"]
    
    customers_data = []
    for i in range(1, 501):
        company = random.choice(companies) + f" {random.randint(1, 99)}"
        contact = f"{random.choice(first_names)} {random.choice(last_names)}"
        city = random.choice(cities)
        country = random.choice(countries)
        customer_since = datetime(2020, 1, 1) + timedelta(days=random.randint(0, 1500))
        
        customers_data.append((
            i, company, contact, f"contact@{company.lower().replace(' ', '')}.com",
            f"+1-555-{random.randint(1000, 9999)}", city, country,
            customer_since.strftime("%Y-%m-%d")
        ))
    
    cursor.executemany(
        "INSERT INTO customers VALUES (?,?,?,?,?,?,?,?)",
        customers_data
    )
    
    # Generate sales
    regions = ["North", "South", "East", "West", "Central"]
    sales_data = []
    
    for sale_id in range(1, 5001):
        employee_id = random.randint(1, 200)
        product_id = random.randint(1, len(products_data))
        customer_id = random.randint(1, 500)
        sale_date = datetime(2022, 1, 1) + timedelta(days=random.randint(0, 1000))
        quantity = random.randint(1, 50)
        region = random.choice(regions)
        
        # Get product price
        cursor.execute("SELECT unit_price FROM products WHERE product_id = ?", (product_id,))
        unit_price = cursor.fetchone()[0]
        total_amount = round(quantity * unit_price, 2)
        
        sales_data.append((
            sale_id, employee_id, product_id, customer_id,
            sale_date.strftime("%Y-%m-%d"), quantity, unit_price, total_amount, region
        ))
    
    cursor.executemany(
        "INSERT INTO sales VALUES (?,?,?,?,?,?,?,?,?)",
        sales_data
    )
    
    conn.commit()
    conn.close()
    
    print(f"Demo database created: {db_path}")
    print(f"  - {len(departments)} departments")
    print(f"  - {len(employees_data)} employees")
    print(f"  - {len(products_data)} products")
    print(f"  - {len(customers_data)} customers")
    print(f"  - {len(sales_data)} sales records")
    
    return db_path


if __name__ == "__main__":
    create_demo_database()
