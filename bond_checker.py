from typing import List, Dict, Any, Optional
from database import DatabaseManager

class PrizeBondChecker:
    """Handle prize bond checking logic"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def check_single_bond(self, bond_number: str, denomination: int, 
                         time_filter: str) -> Optional[Dict[str, Any]]:
        """Check a single bond number"""
        # Clean the bond number (remove any formatting)
        clean_number = self._clean_bond_number(bond_number)
        
        if not self._validate_bond_number(clean_number):
            return None
        
        result = self.db_manager.search_bond_number(
            clean_number, denomination, time_filter
        )
        
        return result
    
    def check_multiple_bonds(self, bond_numbers: List[str], denomination: int,
                           time_filter: str) -> List[Dict[str, Any]]:
        """Check multiple bond numbers"""
        # Clean all bond numbers
        clean_numbers = []
        for number in bond_numbers:
            clean_number = self._clean_bond_number(number)
            if self._validate_bond_number(clean_number):
                clean_numbers.append(clean_number)
        
        if not clean_numbers:
            return []
        
        results = self.db_manager.search_multiple_bonds(
            clean_numbers, denomination, time_filter
        )
        
        return results
    
    def _clean_bond_number(self, bond_number: str) -> str:
        """Clean bond number by removing any non-digit characters"""
        if not bond_number:
            return ""
        
        # Remove any spaces, dashes, or other formatting
        clean_number = ''.join(filter(str.isdigit, bond_number))
        
        # Ensure it's exactly 6 digits by padding with zeros if needed
        if len(clean_number) < 6:
            clean_number = clean_number.zfill(6)
        elif len(clean_number) > 6:
            clean_number = clean_number[:6]  # Truncate if too long
        
        return clean_number
    
    def _validate_bond_number(self, bond_number: str) -> bool:
        """Validate if bond number is a valid 6-digit number"""
        if not bond_number:
            return False
        
        return len(bond_number) == 6 and bond_number.isdigit()
    
    def get_series_numbers(self, start_number: str, end_number: str) -> List[str]:
        """Generate a series of bond numbers"""
        try:
            start_clean = self._clean_bond_number(start_number)
            end_clean = self._clean_bond_number(end_number)
            
            if not (self._validate_bond_number(start_clean) and 
                    self._validate_bond_number(end_clean)):
                return []
            
            start_int = int(start_clean)
            end_int = int(end_clean)
            
            if start_int >= end_int:
                return []
            
            # Limit the range to prevent excessive memory usage
            if end_int - start_int > 10000:
                return []
            
            return [f"{i:06d}" for i in range(start_int, end_int + 1)]
            
        except (ValueError, TypeError):
            return []
    
    def format_prize_amount(self, amount: int) -> str:
        """Format prize amount with proper formatting"""
        if amount >= 1000000:
            return f"{amount/1000000:.1f}M PKR"
        elif amount >= 1000:
            return f"{amount/1000:.0f}K PKR"
        else:
            return f"{amount} PKR"
    
    def get_prize_category(self, amount: int) -> str:
        """Get prize category based on amount"""
        if amount >= 80000000:  # 80M+
            return "First Prize"
        elif amount >= 25000000:  # 25M+
            return "Second Prize" 
        elif amount >= 500000:   # 500K+
            return "Third Prize"
        elif amount >= 300000:   # 300K+
            return "Fourth Prize"
        elif amount >= 40000:    # 40K+
            return "Fifth Prize"
        else:
            return "Consolation Prize"
