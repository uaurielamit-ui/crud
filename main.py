from pydantic import BaseModel, Field
from fastapi import FastAPI,HTTPException
import mysql.connector

def get_connection():
    return mysql.connector.connect(
    host="localhost",
    port=3306,
    user="root",
    password="project",
    database="school"
)

app = FastAPI()


CREATE_PRODUCT = """
    CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description VARCHAR(255) NOT NULL,
    price DECIMAL(10,2),
    quantity INT NOT NULL,
    category VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""
connection = get_connection()
try:
        cursor = connection.cursor()
        cursor.execute(CREATE_PRODUCT)
        connection.commit()
        print("table ready")
except Exception as e:
        print(e)
    

class Products(BaseModel):
    name : str = Field(min_length=1)
    description : str = Field(min_length=1)
    price : float =Field(ge=1)
    quantity :int = Field(ge=1)
    category : str = Field(min_length=1)


@app.post("/products", status_code=201)
def new_product(product:Products):
    query = "INSERT INTO products (name,description, price, quantity, category) VALUES (%s,%s,%s,%s,%s)"
    values = (product.name,product.description,product.price,product.quantity,product.category)
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query,values)
        connection.commit()
    finally:
        cursor.close()
        connection.close()
    return "pruoduct added"

@app.get("/products",status_code=200)
def get_all_products():
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT id, name,description, price, quantity, category FROM products ORDER BY id")
        return cursor.fetchall()
    except Exception as e:
        print(e)
    finally:
        cursor.close()
        connection.close()


@app.get("/products/{id}",status_code=200)
def get_by_id(p_id:int):
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT  id, name,description, price, quantity, category FROM products WHERE id = %s", (p_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()




@app.put("/products/{id}")
def update_product(product:Products,p_id:int):
    query = ("""UPDATE products SET name=%s, description=%s, price=%s, quantity=%s, category=%s WHERE id=%s""")
    values = (product.name,product.description,product.price,product.quantity,product.category,p_id)
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query,values)
        connection.commit()
    finally:
        cursor.close()
        connection.close()
    return "pruoduct change"


@app.delete("/products/{id}")
def delete_product(p_id:int,status_code = 200):
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM products WHERE id = %s", (p_id,))
        print("deleted")
        connection.commit()
    except Exception as e:
        print(e)
    finally:
        cursor.close()
        connection.close()
    return "pruoduct delete"





