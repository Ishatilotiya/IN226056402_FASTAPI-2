
import uvicorn
from fastapi import FastAPI, Query
from pydantic import BaseModel, Field
from typing import Optional, List

app = FastAPI()
products = [
    {"id": 1, "name": "Wireless Mouse", "price": 599, "category": "Electronics", "in_stock": True},
    {"id": 2, "name": "Notebook", "price": 99, "category": "Stationery", "in_stock": True},
    {"id": 3, "name": "Pen Set", "price": 49, "category": "Stationery", "in_stock": True},
    {"id": 4, "name": "USB Cable", "price": 199, "category": "Electronics", "in_stock": False},

    {"id": 5, "name": "Laptop Stand", "price": 1299, "category": "Electronics", "in_stock": True},
    {"id": 6, "name": "Mechanical Keyboard", "price": 2499, "category": "Electronics", "in_stock": True},
    {"id": 7, "name": "Webcam", "price": 1899, "category": "Electronics", "in_stock": False}
]

@app.get("/products")
def get_products():
    return {
        "products": products,
        "total": len(products)
    }
@app.get("/products/category/{category_name}")
def get_by_category(category_name: str):

    result = [
        p for p in products
        if p["category"].lower() == category_name.lower()
    ]

    if not result:
        return {"error": "No products found in this category"}

    return {
        "category": category_name,
        "products": result,
        "total": len(result)
    }

@app.get("/products/instock")
def get_instock():

    available = [
        p for p in products
        if p["in_stock"]
    ]

    return {
        "in_stock_products": available,
        "count": len(available)
    }

@app.get("/store/summary")
def store_summary():

    in_stock_count = len([p for p in products if p["in_stock"]])
    out_stock_count = len(products) - in_stock_count

    categories = list(set([p["category"] for p in products]))

    return {
        "store_name": "My E-commerce Store",
        "total_products": len(products),
        "in_stock": in_stock_count,
        "out_of_stock": out_stock_count,
        "categories": categories
    }

@app.get("/products/search/{keyword}")
def search_products(keyword: str):

    results = [
        p for p in products
        if keyword.lower() in p["name"].lower()
    ]

    if not results:
        return {"message": "No products matched your search"}

    return {
        "keyword": keyword,
        "results": results,
        "total_matches": len(results)
    }
@app.get("/products/deals")
def get_deals():

    cheapest = min(products, key=lambda p: p["price"])
    expensive = max(products, key=lambda p: p["price"])

    return {
        "best_deal": cheapest,
        "premium_pick": expensive
    }

# In The DAY-2
@app.get("/products/filter")
def filter_products(
        category: str = Query(None),
        min_price: int = Query(None),
        max_price: int = Query(None)
):

    # Step 1: start with all products
    filtered_products = products

    # Step 2: filter by category
    if category:
        filtered_products = [
            product for product in filtered_products
            if product["category"].lower() == category.lower()
        ]

    # Step 3: filter by minimum price
    if min_price:
        filtered_products = [
            product for product in filtered_products
            if product["price"] >= min_price
        ]

    # Step 4: filter by maximum price
    if max_price:
        filtered_products = [
            product for product in filtered_products
            if product["price"] <= max_price
        ]

    return {
        "products": filtered_products,
        "total": len(filtered_products)
    }

@app.get("/products/{product_id}/price")
def get_product_price(product_id: int):

    for product in products:

        if product["id"] == product_id:
            return {
                "name": product["name"],
                "price": product["price"]
            }

    return {"error": "Product not found"}

feedback_list = []

class CustomerFeedback(BaseModel):

    customer_name: str = Field(..., min_length=2, max_length=100)
    product_id: int = Field(..., gt=0)
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=300)


@app.post("/feedback")
def submit_feedback(feedback: CustomerFeedback):

    feedback_list.append(feedback.dict())

    return {
        "message": "Feedback submitted successfully",
        "feedback": feedback.dict(),
        "total_feedback": len(feedback_list)
    }

@app.get("/products/summary")
def product_summary():

    in_stock_products = [p for p in products if p["in_stock"]]
    out_of_stock_products = [p for p in products if not p["in_stock"]]

    most_expensive_product = max(products, key=lambda p: p["price"])
    cheapest_product = min(products, key=lambda p: p["price"])

    category_list = list(set(p["category"] for p in products))

    return {
        "total_products": len(products),
        "in_stock_count": len(in_stock_products),
        "out_of_stock_count": len(out_of_stock_products),

        "most_expensive": {
            "name": most_expensive_product["name"],
            "price": most_expensive_product["price"]
        },

        "cheapest": {
            "name": cheapest_product["name"],
            "price": cheapest_product["price"]
        },

        "categories": category_list
    }

class OrderItem(BaseModel):

    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., ge=1, le=50)

class BulkOrder(BaseModel):

    company_name: str = Field(..., min_length=2)
    contact_email: str = Field(..., min_length=5)

    items: List[OrderItem] = Field(..., min_items=1)

@app.post("/orders/bulk")
def place_bulk_order(order: BulkOrder):

    confirmed_items = []
    failed_items = []
    grand_total = 0

    for item in order.items:

        product = next(
            (p for p in products if p["id"] == item.product_id),
            None
        )

        if not product:
            failed_items.append({
                "product_id": item.product_id,
                "reason": "Product not found"
            })

        elif not product["in_stock"]:
            failed_items.append({
                "product_id": item.product_id,
                "reason": f"{product['name']} is out of stock"
            })

        else:
            subtotal = product["price"] * item.quantity

            grand_total += subtotal

            confirmed_items.append({
                "product": product["name"],
                "qty": item.quantity,
                "subtotal": subtotal
            })

    return {
        "company": order.company_name,
        "confirmed": confirmed_items,
        "failed": failed_items,
        "grand_total": grand_total
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)