from datetime import datetime, timedelta
import random
from typing import List, Dict, Any
from database import DatabaseManager

class DataImporter:
    """Handle data import operations for prize bond draws"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def import_sample_data(self, denomination: int) -> bool:
        """Import sample historical data for the last 5 years"""
        try:
            # Generate sample data for the last 5 years
            sample_data = self._generate_sample_data(denomination)
            
            # Insert data into database
            success = self.db_manager.insert_draw_data(sample_data)
            
            return success
            
        except Exception as e:
            print(f"Error importing data: {e}")
            return False
    
    def _generate_sample_data(self, denomination: int) -> List[Dict[str, Any]]:
        """Generate realistic sample data for prize bond draws"""
        data = []
        
        # Define prize structure based on denomination
        prize_structure = self._get_prize_structure(denomination)
        
        # Generate draws for the last 5 years
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=5*365)  # 5 years ago
        
        # Generate draws every 3 months (4 times per year)
        current_date = start_date
        draw_number = 1
        
        while current_date <= end_date:
            # Generate list year
            list_year = str(current_date.year)
            draw_num = f"{denomination}-{draw_number:03d}-{current_date.year}"
            
            # Generate winning numbers for this draw
            for prize_info in prize_structure:
                prize_amount = prize_info['amount']
                prize_position = prize_info['position']
                count = prize_info['count']
                
                # Generate random winning numbers
                winning_numbers = self._generate_random_bond_numbers(count)
                
                for bond_number in winning_numbers:
                    data.append({
                        'draw_number': draw_num,
                        'draw_date': current_date.strftime('%Y-%m-%d'),
                        'denomination': denomination,
                        'bond_number': bond_number,
                        'prize_amount': prize_amount,
                        'prize_position': prize_position,
                        'list_year': list_year
                    })
            
            # Move to next quarter (3 months)
            if current_date.month <= 3:
                current_date = current_date.replace(month=6)
            elif current_date.month <= 6:
                current_date = current_date.replace(month=9)
            elif current_date.month <= 9:
                current_date = current_date.replace(month=12)
            else:
                current_date = current_date.replace(year=current_date.year + 1, month=3)
            
            draw_number += 1
        
        return data
    
    def _get_prize_structure(self, denomination: int) -> List[Dict[str, Any]]:
        """Get prize structure for different denominations"""
        structures = {
            100: [
                {'position': '1st Prize', 'amount': 700000, 'count': 1},
                {'position': '2nd Prize', 'amount': 200000, 'count': 3},
                {'position': '3rd Prize', 'amount': 10000, 'count': 1696},
                {'position': 'Consolation Prize', 'amount': 300, 'count': 297}
            ],
            200: [
                {'position': '1st Prize', 'amount': 750000, 'count': 1},
                {'position': '2nd Prize', 'amount': 250000, 'count': 5},
                {'position': '3rd Prize', 'amount': 12500, 'count': 2394},
                {'position': 'Consolation Prize', 'amount': 750, 'count': 1088}
            ],
            750: [
                {'position': '1st Prize', 'amount': 1500000, 'count': 1},
                {'position': '2nd Prize', 'amount': 500000, 'count': 3},
                {'position': '3rd Prize', 'amount': 25000, 'count': 1696},
                {'position': 'Consolation Prize', 'amount': 1500, 'count': 297}
            ],
            1500: [
                {'position': '1st Prize', 'amount': 3000000, 'count': 1},
                {'position': '2nd Prize', 'amount': 1000000, 'count': 3},
                {'position': '3rd Prize', 'amount': 50000, 'count': 1696},
                {'position': 'Consolation Prize', 'amount': 3000, 'count': 297}
            ],
            7500: [
                {'position': '1st Prize', 'amount': 15000000, 'count': 1},
                {'position': '2nd Prize', 'amount': 5000000, 'count': 3},
                {'position': '3rd Prize', 'amount': 100000, 'count': 1696},
                {'position': 'Consolation Prize', 'amount': 15000, 'count': 297}
            ],
            15000: [
                {'position': '1st Prize', 'amount': 30000000, 'count': 1},
                {'position': '2nd Prize', 'amount': 10000000, 'count': 3},
                {'position': '3rd Prize', 'amount': 200000, 'count': 1199},
                {'position': 'Consolation Prize', 'amount': 30000, 'count': 199}
            ],
            25000: [
                {'position': '1st Prize', 'amount': 50000000, 'count': 1},
                {'position': '2nd Prize', 'amount': 15000000, 'count': 3},
                {'position': '3rd Prize', 'amount': 500000, 'count': 1696},
                {'position': 'Consolation Prize', 'amount': 50000, 'count': 297}
            ],
            40000: [
                {'position': '1st Prize', 'amount': 80000000, 'count': 1},
                {'position': '2nd Prize', 'amount': 30000000, 'count': 5},
                {'position': '3rd Prize', 'amount': 500000, 'count': 2394},
                {'position': 'Consolation Prize', 'amount': 80000, 'count': 1344}
            ]
        }
        
        return structures.get(denomination, structures[100])
    
    def _generate_random_bond_numbers(self, count: int) -> List[str]:
        """Generate random 6-digit bond numbers"""
        numbers = set()
        
        while len(numbers) < count:
            # Generate random 6-digit number
            number = f"{random.randint(0, 999999):06d}"
            numbers.add(number)
        
        return list(numbers)
    
    def import_from_csv(self, file_path: str, denomination: int) -> bool:
        """Import data from CSV file (for future enhancement)"""
        # This method can be implemented to import real data from CSV files
        # For now, it's a placeholder for future functionality
        try:
            # Implementation would go here to read CSV and parse data
            # Expected CSV format: draw_number,draw_date,bond_number,prize_amount,prize_position
            return True
        except Exception as e:
            print(f"Error importing from CSV: {e}")
            return False
    
    def validate_import_data(self, data: List[Dict[str, Any]]) -> bool:
        """Validate imported data structure"""
        required_fields = [
            'draw_number', 'draw_date', 'denomination', 
            'bond_number', 'prize_amount', 'prize_position'
        ]
        
        for record in data:
            for field in required_fields:
                if field not in record:
                    return False
                
            # Validate bond number format
            if not isinstance(record['bond_number'], str) or len(record['bond_number']) != 6:
                return False
                
            # Validate numeric fields
            if not isinstance(record['denomination'], int) or record['denomination'] <= 0:
                return False
                
            if not isinstance(record['prize_amount'], int) or record['prize_amount'] <= 0:
                return False
        
        return True
