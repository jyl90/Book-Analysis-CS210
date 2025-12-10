#!/usr/bin/env python3

import sqlite3

DB_NAME = 'books.db'

def get_ratings_by_category():
    """Get average ratings by category"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT category, 
            ROUND(AVG(rating), 2) as avg_rating, 
            COUNT(*) as count
        FROM books 
        WHERE category IS NOT NULL 
            AND category != 'Unknown' 
            AND rating > 0
        GROUP BY category
        HAVING COUNT(*) >= 2
        ORDER BY avg_rating DESC
        LIMIT 15
    ''')
    
    results = cursor.fetchall()
    conn.close()
    
    return [{'category': row[0], 'avg_rating': row[1], 'count': row[2]} for row in results]

def get_publications_by_year():
    """Get publications by year"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT year, COUNT(*) as count
        FROM books 
        WHERE year IS NOT NULL 
            AND year >= 1900
            AND year <= 2024
        GROUP BY year
        HAVING COUNT(*) >= 1
        ORDER BY year
    ''')
    
    results = cursor.fetchall()
    conn.close()
    
    return [{
        'year': row[0],
        'count': row[1]
    } for row in results]