import sqlite3
import pandas as pd

def get_connection(db_name):

    try:
        return sqlite3.connect(db_name)
    except Exception as e:
        print(f"Error: {e}")
        raise e

def create_information_in_table(connection):
    query = """
    CREATE TABLE IF NOT EXISTS ecommercedata (
        id INTEGER PRIMARY KEY, 
        customer_name TEXT,
        email TEXT UNIQUE,
        purchase_order INTEGER,
        item TEXT
    )
    """
    try: 
        with connection:
            connection.execute(query) # this does the same as cursor.execute
            print("Table was created succesfully")
    except Exception as e:
        print(f"Error: {e}") 

def insert_user(connection, customer_name:str, purchase_order:int, email:str, item:str):
    query = "INSERT INTO ecommercedata (customer_name, purchase_order, email, item) VALUES (?, ?, ?, ?)"
    try: 
        with connection:
            connection.execute(query, (customer_name, purchase_order, email, item))
        print(f"User {customer_name} was added to the database")
    except Exception as e:
        print(f"Error: {e}")

def request_info(connection, condition:str = None):
    query = "SELECT * FROM ecommercedata"
    if condition:
        query += f" WHERE {condition}"
    try:
        with connection:
            rows = connection.execute(query).fetchall()
        return rows
    except Exception as e:
        print(f"Error: {e}")

def request_by_email(connection, email:str):
    query = """SELECT * FROM ecommercedata WHERE email = ?"""
    try:
        with connection:
            return connection.execute(query, (email,)).fetchall()
    except Exception as e:
        print(f"Error: {e}")
        

def delete_user(connection, user_id:int):
    query = "DELETE FROM ecommercedata WHERE id = ?"
    try: 
        with connection:
            connection.execute(query, (user_id,))
        print(f"USER ID: {user_id} was deleted!") 
    except Exception as e:
        print(f"Error: {e}")       


def update_user(connection, user_id:int, additional_po:int):
    query = """
    UPDATE ecommercedata
    SET purchase_order = purchase_order + ?
    WHERE id = ?   
    """
    try:
        with connection:
            connection.execute(query, (additional_po, user_id))
        print(f"PO updated for {user_id}")
    except Exception as e:
        print(f"Error: {e}")        

def add_multiple_people(connection, users:list[tuple[str, str, int, str]]):
    query = """
        INSERT INTO ecommercedata (customer_name, email, purchase_order, item) VALUES (?, ?, ?, ?)
    """
    try: 
        with connection:
            connection.executemany(query, users)
            print(f"{len(users)}")
    except Exception as e:
        print(f"Error {e}")        


def main():
    connection = get_connection("ecommerce_data.db")
    try:
    #creating the information table to store data
        create_information_in_table(connection)
        while True:
            start = input("Enter option (Add, Delete, Update, Search, Add Many, Quit):").lower()

            if start == 'quit':
                print("program has ended")
                with sqlite3.connect("ecommerce_data.db") as conn:
                    pd.read_sql("SELECT * FROM ecommercedata", conn).to_csv("ecommerce.csv", index = False)
                    print("Database succesfully transfered to csv file")
                break


            elif start == 'add':

                try:   
                    customer_name = input("Enter the customer name as written on the website: ")
                    purchase_order = int(input("Enter the PO number as written on the website: "))
                    email = input("Enter the customer email")
                    item = input("Enter the item that the customer bought ")

                except ValueError:
                    print("Enter a number for the PO")
                    continue
            
                if not customer_name or not email or not item:
                    print("Customer, email, and item name are required: ")
                    continue
            
                try:
                    insert_user(connection, customer_name, purchase_order, email, item)

                except sqlite3.IntegrityError:
                    print("That email already exists. Use a different email or update the existing user.")    

            elif start == 'search':
                mode = input("Search mode: 'all' or 'email'? ").strip()
                if mode == 'email':
                    email = input("enter the users email: ").strip()
                    rows = request_by_email(connection , email)
                else:
                    rows = request_info(connection)
                
                if not rows:
                    print("No customers found.")
                else:
                    for row in rows:
                        print(row)

            elif start == 'delete':
                try:
                    user_id = int(input("Enter the primary id of who you would like to delete: ")) 
                    delete_user(connection, user_id)
                except Exception as e:
                    print(f"Error: {e}")
                    print("Enter a number ONLY!")    

            elif start == 'update':
                user_id = int(input("Enter the primary ID of the user: "))
                additional_po = int(input("Enter the new PO placed by the customer: "))
                update_user(connection, user_id, additional_po)

            elif start == 'add many':
                batch: list[tuple[str, str, int, str]] = []
    
                while True:
                    choice = input("Press 1 to add one more, Press 2 to quit: ").strip()
        
                    if choice == "2":
                        break
        
                    elif choice == "1":

                        customer_name = input("Enter the customer name: ").strip()
                        email = input("Enter the customer email: ").strip()
                        item = input("Enter the item that the customer purchase: ").strip()

                        try:
                            purchase_order = int(input("Enter the PO number of the customer: "))

                        except ValueError:
                            print("PO must be a number")
                            continue  # ask again
            
                        batch.append((customer_name, email, purchase_order, item))
        
                    else:
                        print("Invalid choice, enter 1 or 2.")
    
                if batch:
                    add_multiple_people(connection, batch) 
                else:
                    print("No entries added")
            
    finally:
        connection.close()

if __name__ == "__main__":
    main()    