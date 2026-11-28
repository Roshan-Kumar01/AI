"""LangChain tools and Groq-backed conversational shopping agent."""

import os
import sqlite3
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from langchain.agents import create_agent as build_langchain_agent
from langchain_core.tools import tool
from langchain_groq import ChatGroq

from src.setup_db import DB_PATH, create_database

load_dotenv()


@tool
def search_products(query: str = "", max_price: Optional[float] = None,
                    min_rating: Optional[float] = None,
                    organic_only: bool = False) -> list[dict]:
    """Search the store catalog by product words, maximum price, minimum average review rating, and organic status. Use this for shopping recommendations and filtering."""
    create_database()
    sql = """SELECT p.id, p.name, p.category, p.price, p.description, p.is_organic,
                    ROUND(AVG(r.rating), 2) AS avg_rating, COUNT(r.rating) AS review_count
             FROM products p LEFT JOIN reviews r ON r.product_id = p.id WHERE 1=1"""
    params: list = []
    if query.strip():
        words = [w for w in query.strip().split() if w]
        for word in words:
            sql += " AND (p.name LIKE ? OR p.category LIKE ? OR p.description LIKE ?)"
            params.extend([f"%{word}%"] * 3)
    if max_price is not None:
        sql += " AND p.price <= ?"
        params.append(max_price)
    if organic_only:
        sql += " AND p.is_organic = 1"
    sql += " GROUP BY p.id HAVING COALESCE(AVG(r.rating), 0) >= ? ORDER BY avg_rating DESC, p.price ASC LIMIT 12"
    params.append(min_rating or 0)
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(sql, params).fetchall()]


@tool
def place_order(product_name: str) -> dict:
    """Place an order for one specific catalog item by its exact or distinctive name. Use only after the user explicitly asks to buy, order, or purchase it. This inserts a record into the orders table."""
    create_database()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, name, price FROM products WHERE name = ? COLLATE NOCASE",
            (product_name.strip(),),
        ).fetchall()
        if not rows:
            rows = conn.execute(
                "SELECT id, name, price FROM products WHERE name LIKE ? COLLATE NOCASE LIMIT 2",
                (f"%{product_name.strip()}%",),
            ).fetchall()
        if not rows:
            return {"success": False, "message": f"I couldn't find '{product_name}' in the catalog. Search for it first."}
        if len(rows) > 1:
            return {"success": False, "message": "More than one product matches. Please specify the exact product name: " + ", ".join(r["name"] for r in rows)}
        item = rows[0]
        cursor = conn.execute(
            "INSERT INTO orders (product_id, product_name, price) VALUES (?, ?, ?)",
            (item["id"], item["name"], item["price"]),
        )
        return {"success": True, "order_id": cursor.lastrowid, "product_name": item["name"], "price": item["price"]}


def create_agent():
    """Build the Groq gpt-oss-120b LangChain agent."""
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("Set GROQ_API_KEY in your environment or .env file to start the shopping agent.")
    llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)
    system_prompt = (
        "You are a helpful shopping assistant for a small grocery store. Use search_products "
        "for catalog, price, organic, and rating questions; never invent products, prices, or "
        "ratings. Translate the user's filters into tool arguments and show matching items with "
        "prices and average ratings. If no results match, say so and offer to broaden the search. "
        "Only call place_order when the user clearly asks to buy/order/purchase a specific item. "
        "Before ordering, make sure the exact catalog item is clear; ask a question if ambiguous. "
        "After a successful tool call, confirm the item and price."
    )
    return build_langchain_agent(model=llm, tools=[search_products, place_order], system_prompt=system_prompt)
