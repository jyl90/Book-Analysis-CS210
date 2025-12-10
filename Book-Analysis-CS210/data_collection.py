#!/usr/bin/env python3

import requests
import time
import random
import sqlite3
from database import save_book

API_KEY = "AIzaSyAzG0qfpeuH7tvDg9DiFB4a22BwIHLDGa0"
BASE_URL = "https://www.googleapis.com/books/v1/volumes"

def search_books(query, max_results=10, start_index=0):
    """Search books with pagination"""
    max_results = min(40, max_results)
    
    params = {
        'q': query,
        'maxResults': max_results,
        'startIndex': start_index,
        'key': API_KEY
    }
    
    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
        
        if response.status_code == 429 or response.status_code == 503:
            print(f"Rate limited. Waiting 60 seconds...")
            time.sleep(60)
            return search_books(query, max_results, start_index)
            
        if response.status_code != 200:
            print(f"API Error {response.status_code}: {response.text[:100]}")
            return None
            
        data = response.json()
        
        if 'error' in data:
            print(f"API Error: {data['error'].get('message', 'Unknown error')}")
            if data['error'].get('code') == 429:
                print("Rate limit exceeded. Waiting 5 minutes...")
                time.sleep(300)
            return None
            
        return data.get('items', [])
        
    except Exception as e:
        print(f"Request failed: {e}")
        return None

def extract_book_info(item):
    """Extract book information"""
    try:
        info = item.get('volumeInfo', {})
        
        title = info.get('title', '').strip()
        if not title:
            return None
        
        book_id = item.get('id', '').strip()
        if not book_id:
            return None
        
        date = info.get('publishedDate', '')
        year = None
        if date and len(date) >= 4 and date[:4].isdigit():
            year = int(date[:4])
            if year < 1000 or year > 2024:
                year = None
        
        if not year:
            return None
        
        categories = info.get('categories', [])
        category = 'Unknown'
        if categories:
            if isinstance(categories, list):
                category = str(categories[0]).strip()
            else:
                category = str(categories).strip()
        
        authors = info.get('authors', [])
        author = 'Unknown'
        if authors:
            if isinstance(authors, list):
                author = ', '.join([str(a).strip() for a in authors[:2]])
            else:
                author = str(authors).strip()
        
        rating = info.get('averageRating', 0.0)
        try:
            rating = float(rating)
            if rating < 0 or rating > 5:
                rating = 0.0
        except:
            rating = 0.0
        
        return {
            'id': book_id,
            'title': title[:200],
            'author': author[:100],
            'rating': rating,
            'year': year,
            'category': category[:50]
        }
        
    except Exception as e:
        return None

def collect_new_books_by_category(categories, books_per_category=5):
    """Collect NEW books (not already in database) with better rate limiting"""
    total_new = 0
    
    conn = sqlite3.connect('books.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM books")
    existing_ids = set(row[0] for row in cursor.fetchall())
    conn.close()
    
    print(f"Starting with {len(existing_ids)} existing books")
    
    for category in categories:
        print(f"\nCollecting '{category}' (Target: {books_per_category})")
        
        collected = 0
        start_index = 0
        attempts = 0
        max_attempts = 5
        
        while collected < books_per_category and attempts < max_attempts:
            attempts += 1
            
            if attempts > 1:
                delay = random.uniform(2.0, 5.0)
                print(f"Waiting {delay:.1f} seconds before next request...")
                time.sleep(delay)
            
            items = search_books(f'subject:{category}', 10, start_index)
            
            if not items:
                print("No more results or API limit reached")
                break
            
            page_new = 0
            for item in items:
                if collected >= books_per_category:
                    break
                
                book = extract_book_info(item)
                
                if book and book['id'] not in existing_ids:
                    if save_book(book):
                        existing_ids.add(book['id'])
                        collected += 1
                        total_new += 1
                        page_new += 1
            
            print(f"Page {attempts}: {len(items)} items -> {page_new} new")
            
            start_index += len(items)
            
            if collected < books_per_category and len(items) > 0:
                time.sleep(random.uniform(2.0, 4.0))
        
        print(f"Found {collected} new books for '{category}'")
        
        if category != categories[-1]:
            time.sleep(random.uniform(3.0, 6.0))
    
    print(f"\nTotal new books collected: {total_new}")
    
    return total_new