import sqlite3
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import threading

class DatabaseManager:
    """Manages SQLite database operations for prize bond data"""
    
    def __init__(self, db_path: str = "prize_bonds.db"):
        self.db_path = db_path
        self.lock = threading.Lock()
        self.init_database()
    
    def init_database(self):
        """Initialize the database and create tables"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create prize_draws table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS prize_draws (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    draw_number TEXT NOT NULL,
                    draw_date DATE NOT NULL,
                    denomination INTEGER NOT NULL,
                    bond_number TEXT NOT NULL,
                    prize_amount INTEGER NOT NULL,
                    prize_position TEXT NOT NULL,
                    list_year TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(draw_number, denomination, bond_number, prize_position)
                )
            ''')
            
            # Create indexes for faster searches
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_bond_number ON prize_draws(bond_number)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_denomination ON prize_draws(denomination)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_draw_date ON prize_draws(draw_date)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_draw_number ON prize_draws(draw_number)')
            
            conn.commit()
            conn.close()
    
    def insert_draw_data(self, draw_data: List[Dict[str, Any]]) -> bool:
        """Insert draw data into the database"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                for record in draw_data:
                    cursor.execute('''
                        INSERT OR IGNORE INTO prize_draws 
                        (draw_number, draw_date, denomination, bond_number, 
                         prize_amount, prize_position, list_year)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        record['draw_number'],
                        record['draw_date'],
                        record['denomination'],
                        record['bond_number'],
                        record['prize_amount'],
                        record['prize_position'],
                        record.get('list_year', '')
                    ))
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error inserting data: {e}")
            return False
    
    def search_bond_number(self, bond_number: str, denomination: int, 
                          time_filter: str = "All Time") -> Optional[Dict[str, Any]]:
        """Search for a specific bond number"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Build date filter
                date_condition = self._get_date_condition(time_filter)
                
                query = '''
                    SELECT draw_number, draw_date, denomination, bond_number,
                           prize_amount, prize_position, list_year
                    FROM prize_draws
                    WHERE bond_number = ? AND denomination = ?
                '''
                
                params = [bond_number, denomination]
                
                if date_condition:
                    query += f" AND {date_condition[0]}"
                    params.extend(date_condition[1])
                
                query += " ORDER BY draw_date DESC LIMIT 1"
                
                cursor.execute(query, params)
                result = cursor.fetchone()
                
                conn.close()
                
                if result:
                    return {
                        'draw_number': result[0],
                        'draw_date': result[1],
                        'denomination': result[2],
                        'bond_number': result[3],
                        'prize_amount': result[4],
                        'prize_position': result[5],
                        'list_year': result[6]
                    }
                
                return None
        except Exception as e:
            print(f"Error searching bond number: {e}")
            return None
    
    def search_multiple_bonds(self, bond_numbers: List[str], denomination: int,
                            time_filter: str = "All Time") -> List[Dict[str, Any]]:
        """Search for multiple bond numbers"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Build date filter
                date_condition = self._get_date_condition(time_filter)
                
                # Create placeholders for bond numbers
                placeholders = ','.join(['?' for _ in bond_numbers])
                
                query = f'''
                    SELECT bond_number, draw_number, draw_date, denomination,
                           prize_amount, prize_position, list_year
                    FROM prize_draws
                    WHERE bond_number IN ({placeholders}) AND denomination = ?
                '''
                
                params = bond_numbers + [denomination]
                
                if date_condition:
                    query += f" AND {date_condition[0]}"
                    params.extend(date_condition[1])
                
                query += " ORDER BY draw_date DESC"
                
                cursor.execute(query, params)
                results = cursor.fetchall()
                
                conn.close()
                
                # Process results
                winning_bonds = {}
                for result in results:
                    bond_num = result[0]
                    if bond_num not in winning_bonds:  # Keep only the most recent win
                        winning_bonds[bond_num] = {
                            'bond_number': result[0],
                            'draw_number': result[1],
                            'draw_date': result[2],
                            'denomination': result[3],
                            'prize_amount': result[4],
                            'prize_position': result[5],
                            'list_year': result[6],
                            'won': True
                        }
                
                # Create results list including non-winning numbers
                final_results = []
                for bond_number in bond_numbers:
                    if bond_number in winning_bonds:
                        final_results.append(winning_bonds[bond_number])
                    else:
                        final_results.append({
                            'bond_number': bond_number,
                            'won': False,
                            'prize_amount': 0
                        })
                
                return final_results
        except Exception as e:
            print(f"Error searching multiple bonds: {e}")
            return []
    
    def _get_date_condition(self, time_filter: str) -> Optional[tuple]:
        """Get date condition for time filter"""
        if time_filter == "All Time":
            return None
        
        today = datetime.now().date()
        
        if time_filter == "Latest Draw":
            # Get the most recent draw date
            return ("draw_date = (SELECT MAX(draw_date) FROM prize_draws)", [])
        elif time_filter == "Last 3 Months":
            cutoff_date = today - timedelta(days=90)
            return ("draw_date >= ?", [cutoff_date])
        elif time_filter == "Last 6 Months":
            cutoff_date = today - timedelta(days=180)
            return ("draw_date >= ?", [cutoff_date])
        elif time_filter == "Last 1 Year":
            cutoff_date = today - timedelta(days=365)
            return ("draw_date >= ?", [cutoff_date])
        elif time_filter == "Last 3 Years":
            cutoff_date = today - timedelta(days=1095)
            return ("draw_date >= ?", [cutoff_date])
        elif time_filter == "Last 5 Years":
            cutoff_date = today - timedelta(days=1825)
            return ("draw_date >= ?", [cutoff_date])
        
        return None
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Total records
                cursor.execute("SELECT COUNT(*) FROM prize_draws")
                total_records = cursor.fetchone()[0]
                
                # Denominations count
                cursor.execute("SELECT COUNT(DISTINCT denomination) FROM prize_draws")
                denominations_count = cursor.fetchone()[0]
                
                # Records by denomination
                cursor.execute("""
                    SELECT denomination, COUNT(*) 
                    FROM prize_draws 
                    GROUP BY denomination 
                    ORDER BY denomination
                """)
                by_denomination = dict(cursor.fetchall())
                
                # Date range
                cursor.execute("SELECT MIN(draw_date), MAX(draw_date) FROM prize_draws")
                date_range_result = cursor.fetchone()
                date_range = None
                if date_range_result[0] and date_range_result[1]:
                    date_range = {
                        'earliest': date_range_result[0],
                        'latest': date_range_result[1]
                    }
                
                conn.close()
                
                return {
                    'total_records': total_records,
                    'denominations_count': denominations_count,
                    'by_denomination': by_denomination,
                    'date_range': date_range
                }
        except Exception as e:
            print(f"Error getting database stats: {e}")
            return {
                'total_records': 0,
                'denominations_count': 0,
                'by_denomination': {},
                'date_range': None
            }
    
    def get_detailed_stats(self) -> Dict[str, Any]:
        """Get detailed statistics for the statistics page"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Total records
                cursor.execute("SELECT COUNT(*) FROM prize_draws")
                total_records = cursor.fetchone()[0]
                
                # Prize distribution
                cursor.execute("""
                    SELECT prize_amount, COUNT(*) 
                    FROM prize_draws 
                    GROUP BY prize_amount 
                    ORDER BY prize_amount DESC
                """)
                prize_distribution = dict(cursor.fetchall())
                
                # Recent draws (last 10)
                cursor.execute("""
                    SELECT DISTINCT draw_number, draw_date, denomination
                    FROM prize_draws 
                    ORDER BY draw_date DESC 
                    LIMIT 10
                """)
                recent_draws = [
                    {'draw_number': row[0], 'draw_date': row[1], 'denomination': row[2]}
                    for row in cursor.fetchall()
                ]
                
                # Monthly frequency
                cursor.execute("""
                    SELECT strftime('%Y-%m', draw_date) as month, COUNT(DISTINCT draw_number)
                    FROM prize_draws 
                    GROUP BY month
                    ORDER BY month DESC
                    LIMIT 12
                """)
                monthly_frequency = dict(cursor.fetchall())
                
                conn.close()
                
                return {
                    'total_records': total_records,
                    'prize_distribution': prize_distribution,
                    'recent_draws': recent_draws,
                    'monthly_frequency': monthly_frequency
                }
        except Exception as e:
            print(f"Error getting detailed stats: {e}")
            return {
                'total_records': 0,
                'prize_distribution': {},
                'recent_draws': [],
                'monthly_frequency': {}
            }
    
    def clear_all_data(self):
        """Clear all data from the database"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM prize_draws")
                conn.commit()
                conn.close()
        except Exception as e:
            print(f"Error clearing data: {e}")
