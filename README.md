# PrizeBondTracker

A comprehensive Streamlit web application for tracking and checking Pakistan Prize Bonds. This application allows users to check bond numbers, import data from various file formats, and manage prize bond databases with winner verification functionality.

## Features

### 🔍 Bond Checking
- **Single Number Check**: Check individual 6-digit bond numbers
- **Multiple Numbers Check**: Check multiple bond numbers at once (comma-separated)
- **Series Check**: Check a range of bond numbers (e.g., 123400 to 123500)
- **Time Filtering**: Filter results by time ranges (Latest Draw, Last 3/6/12 months, etc.)
- **Multiple Denominations**: Support for all major prize bond denominations (100 PKR to 40,000 PKR)

### 📊 Data Management
- **Sample Data Import**: Import realistic sample data for testing
- **Manual Data Import**: Import data from JSON, TXT, and PDF files
- **Database Statistics**: View comprehensive database statistics and analytics
- **Data Clearing**: Clear database with confirmation safeguards

### 📈 Statistics & Analytics
- **Prize Distribution**: View prize amount distribution across draws
- **Recent Draws**: Track recent prize bond draws
- **Monthly Frequency**: Analyze draw frequency over time
- **Database Health**: Monitor database size and record counts

## Supported Denominations

- 100 PKR
- 200 PKR
- 750 PKR
- 1,500 PKR
- 7,500 PKR
- 15,000 PKR
- 25,000 PKR
- 40,000 PKR

## Installation & Setup

### Prerequisites
- Python 3.11 or higher
- pip package manager

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/prizebond-tracker.git
   cd prizebond-tracker
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   streamlit run app.py
   ```

4. **Access the application**
   - Open your browser and go to `http://localhost:8501`

## Dependencies

- **streamlit>=1.48.1**: Web application framework
- **pandas>=2.3.1**: Data manipulation and analysis
- **pypdf2>=3.0.1**: PDF file processing
- **python-docx>=1.2.0**: DOCX file processing

## Project Structure

```
PrizeBondTracker/
├── app.py                 # Main Streamlit application
├── database.py            # SQLite database management
├── bond_checker.py        # Bond checking logic
├── data_importer.py       # Data import functionality
├── pyproject.toml         # Project dependencies
├── uv.lock               # Dependency lock file
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## Database Schema

The application uses SQLite with the following schema:

```sql
CREATE TABLE prize_draws (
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
);
```

## Usage Guide

### Checking Prize Bonds

1. **Select Denomination**: Choose the prize bond denomination from the dropdown
2. **Choose Time Range**: Select the time period for checking (Latest Draw, Last 3 Months, etc.)
3. **Select Checking Mode**:
   - **Single Number**: Enter one 6-digit bond number
   - **Multiple Numbers**: Enter comma-separated bond numbers
   - **Series Check**: Enter start and end numbers for a range
4. **Check Results**: View winning bonds with prize amounts and draw details

### Importing Data

1. **Sample Data**: Import realistic sample data for testing
2. **Manual Import**: Upload JSON, TXT, or PDF files containing bond data
3. **File Formats Supported**:
   - **JSON**: Structured data with bond numbers
   - **TXT**: Plain text with 6-digit numbers
   - **PDF**: PDF documents containing bond numbers

### Data Management

- **Database Status**: View total records, denominations, and date ranges
- **Statistics**: Analyze prize distribution and draw frequency
- **Clear Data**: Safely clear all database records

## File Import Formats

### JSON Format Example
```json
[
  "123456",
  "789012",
  "345678"
]
```

### TXT Format Example
```
123456
789012
345678
```

### PDF Format
- The application extracts 6-digit numbers from PDF text content
- Supports multiple pages and various PDF layouts

## API Reference

### DatabaseManager Class
- `insert_draw_data(data)`: Insert draw records into database
- `search_bond_number(number, denomination, time_filter)`: Search single bond
- `search_multiple_bonds(numbers, denomination, time_filter)`: Search multiple bonds
- `get_database_stats()`: Get database statistics
- `clear_all_data()`: Clear all database records

### PrizeBondChecker Class
- `check_single_bond(number, denomination, time_filter)`: Check single bond
- `check_multiple_bonds(numbers, denomination, time_filter)`: Check multiple bonds
- `get_series_numbers(start, end)`: Generate number series

### DataImporter Class
- `import_sample_data(denomination)`: Import sample data
- `validate_import_data(data)`: Validate data structure

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the [MIT License](LICENSE).

## Support

For issues, questions, or feature requests, please open an issue on GitHub.

## Disclaimer

This application is for educational and informational purposes only. The prize bond data used is sample data and may not reflect actual prize bond draws. Always verify results with official sources.

---

**Built with ❤️ using umerrehan26-glitch**
