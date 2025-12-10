#!/usr/bin/env python3

import sqlite3
import os

DB_NAME = 'books.db'

def init_db():
    """Initialize database with proper schema"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('DROP TABLE IF EXISTS books')
    
    cursor.execute('''
        CREATE TABLE books (id TEXT PRIMARY KEY, title TEXT, author TEXT, rating REAL, year INTEGER, category TEXT)
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_category ON books(category)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_rating ON books(rating)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_year ON books(year)')
    
    conn.commit()
    conn.close()
    print(f"Database '{DB_NAME}' initialized successfully")

def save_book(book):
    """Save a book, returns True if new, False if updated"""
    try:
        if not book or not book.get('id'):
            return False
        
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id FROM books WHERE id = ?", (book['id'],))
        exists = cursor.fetchone()
        
        if exists:
            cursor.execute('''
                UPDATE books 
                SET title = ?, author = ?, rating = ?, year = ?, category = ?
                WHERE id = ?
            ''', (book['title'], book['author'], book['rating'], book['year'], book['category'], book['id']))
            is_new = False
        else:
            cursor.execute('''
                INSERT INTO books (id, title, author, rating, year, category)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (book['id'], book['title'], book['author'], book['rating'], book['year'], book['category']))
            is_new = True
        
        conn.commit()
        conn.close()
        
        return is_new
        
    except Exception as e:
        print(f"Database error: {e}")
        return False

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def get_database_stats():
    """Get comprehensive database statistics"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    stats = {}
    
    cursor.execute("SELECT COUNT(*) FROM books")
    stats['total_books'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(DISTINCT category) FROM books WHERE category IS NOT NULL AND category != 'Unknown'")
    stats['unique_categories'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT AVG(rating) FROM books WHERE rating > 0")
    stats['avg_rating'] = cursor.fetchone()[0] or 0
    
    cursor.execute('''
        SELECT category, COUNT(*) as count, AVG(rating) as avg_rating
        FROM books 
        WHERE category IS NOT NULL AND category != 'Unknown'
        GROUP BY category
        HAVING COUNT(*) >= 1
        ORDER BY count DESC
        LIMIT 10
    ''')
    stats['top_categories'] = cursor.fetchall()
    
    conn.close()
    
    return stats

def get_recent_books(limit=10):
    """Get recently added books"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT title, author, rating, category 
        FROM books 
        ORDER BY rowid DESC 
        LIMIT ?
    ''', (limit,))
    
    books = cursor.fetchall()
    conn.close()
    return books

def cleanup_database():
    """Remove duplicate entries"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM books")
    before = cursor.fetchone()[0]
    
    cursor.execute('''
        DELETE FROM books 
        WHERE rowid NOT IN (
            SELECT MIN(rowid) 
            FROM books 
            GROUP BY id
        )
    ''')
    
    cursor.execute("SELECT COUNT(*) FROM books")
    after = cursor.fetchone()[0]
    
    removed = before - after
    if removed > 0:
        print(f"Removed {removed} duplicate entries")
    
    conn.commit()
    conn.close()
    
    return removed