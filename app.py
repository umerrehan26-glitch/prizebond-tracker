import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import re
import json
import PyPDF2
from docx import Document
from database import DatabaseManager
from bond_checker import PrizeBondChecker
from data_importer import DataImporter

# Initialize session state
if 'db_manager' not in st.session_state:
    st.session_state.db_manager = DatabaseManager()
    st.session_state.bond_checker = PrizeBondChecker(st.session_state.db_manager)
    st.session_state.data_importer = DataImporter(st.session_state.db_manager)

def main():
    st.set_page_config(
        page_title="All Prize Bond Draw",
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🎯 All Prize Bond Draw Checker")
    st.markdown("*Check your Pakistani Prize Bonds (100 PKR to 1500 PKR)*")
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    menu_option = st.sidebar.selectbox(
        "Choose an option:",
        ["🔍 Check Prize Bonds", "📊 Data Management", "📈 Statistics"]
    )
    
    if menu_option == "🔍 Check Prize Bonds":
        show_bond_checker()
    elif menu_option == "📊 Data Management":
        show_data_management()
    elif menu_option == "📈 Statistics":
        show_statistics()

def show_bond_checker():
    st.header("Prize Bond Checker")
    
    # Bond denomination selection
    col1, col2 = st.columns([1, 2])
    
    with col1:
        denomination = st.selectbox(
            "Select Bond Denomination (PKR):",
            [100, 200, 750, 1500, 7500, 15000, 25000, 40000],
            key="denomination"
        )
    
    with col2:
        time_filter = st.selectbox(
            "Time Range:",
            ["Latest Draw", "Last 3 Months", "Last 6 Months", "Last 1 Year", "Last 3 Years", "Last 5 Years", "All Time"],
            key="time_filter"
        )
    
    # Checking mode selection
    st.subheader("Select Checking Mode")
    
    check_mode = st.radio(
        "Choose checking mode:",
        ["Single Number Check", "Multiple Numbers Check", "Series Check"],
        horizontal=True
    )
    
    if check_mode == "Single Number Check":
        show_single_check(denomination, time_filter)
    elif check_mode == "Multiple Numbers Check":
        show_multiple_check(denomination, time_filter)
    elif check_mode == "Series Check":
        show_series_check(denomination, time_filter)

def show_single_check(denomination, time_filter):
    st.subheader("Single Number Check")
    
    bond_number = st.text_input(
        "Enter 6-digit bond number:",
        placeholder="123456",
        key="single_number"
    )
    
    if bond_number:
        # Validate number format
        if validate_bond_number(bond_number):
            if st.button("Check Prize Bond", type="primary"):
                with st.spinner("Checking your bond number..."):
                    result = st.session_state.bond_checker.check_single_bond(
                        bond_number, denomination, time_filter
                    )
                    display_single_result(result, bond_number, denomination)
        else:
            st.error("Please enter a valid 6-digit bond number")

def show_multiple_check(denomination, time_filter):
    st.subheader("Multiple Numbers Check")
    
    st.info("Enter multiple 6-digit numbers separated by commas (e.g., 123456, 789012, 345678)")
    
    bond_numbers = st.text_area(
        "Enter bond numbers:",
        placeholder="123456, 789012, 345678",
        key="multiple_numbers",
        height=100
    )
    
    if bond_numbers:
        numbers_list = [num.strip() for num in bond_numbers.split(',') if num.strip()]
        
        # Validate all numbers
        valid_numbers = []
        invalid_numbers = []
        
        for num in numbers_list:
            if validate_bond_number(num):
                valid_numbers.append(num)
            else:
                invalid_numbers.append(num)
        
        if invalid_numbers:
            st.error(f"Invalid numbers found: {', '.join(invalid_numbers)}")
        
        if valid_numbers:
            st.success(f"Found {len(valid_numbers)} valid bond numbers")
            
            if st.button("Check Multiple Bonds", type="primary"):
                with st.spinner(f"Checking {len(valid_numbers)} bond numbers..."):
                    results = st.session_state.bond_checker.check_multiple_bonds(
                        valid_numbers, denomination, time_filter
                    )
                    display_multiple_results(results, denomination)

def show_series_check(denomination, time_filter):
    st.subheader("Series Check")
    
    st.info("Check all numbers in a series range (e.g., from 123400 to 123500)")
    
    col1, col2 = st.columns(2)
    
    with col1:
        start_number = st.text_input(
            "Start Number:",
            placeholder="123400",
            key="series_start"
        )
    
    with col2:
        end_number = st.text_input(
            "End Number:",
            placeholder="123500",
            key="series_end"
        )
    
    if start_number and end_number:
        if validate_bond_number(start_number) and validate_bond_number(end_number):
            start_int = int(start_number)
            end_int = int(end_number)
            
            if start_int < end_int:
                range_size = end_int - start_int + 1
                
                if range_size <= 1000:  # Limit to prevent excessive queries
                    st.info(f"This will check {range_size} numbers")
                    
                    if st.button("Check Series", type="primary"):
                        with st.spinner(f"Checking series of {range_size} numbers..."):
                            series_numbers = [f"{i:06d}" for i in range(start_int, end_int + 1)]
                            results = st.session_state.bond_checker.check_multiple_bonds(
                                series_numbers, denomination, time_filter
                            )
                            display_multiple_results(results, denomination, is_series=True)
                else:
                    st.error("Series range too large. Maximum 1000 numbers allowed.")
            else:
                st.error("End number must be greater than start number")
        else:
            st.error("Please enter valid 6-digit numbers")

def validate_bond_number(number):
    """Validate if the number is a valid 6-digit bond number"""
    if not number:
        return False
    
    # Remove any spaces or formatting
    clean_number = re.sub(r'[^\d]', '', number)
    
    # Check if it's exactly 6 digits
    return len(clean_number) == 6 and clean_number.isdigit()

def display_single_result(result, bond_number, denomination):
    """Display result for single bond check"""
    if result:
        st.success("🎉 Congratulations! You won a prize!")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Bond Number", bond_number)
            st.metric("Denomination", f"{denomination} PKR")
            st.metric("Prize Amount", f"{result['prize_amount']:,} PKR")
        
        with col2:
            st.metric("Draw Number", result['draw_number'])
            st.metric("Draw Date", result['draw_date'])
            st.metric("Prize Position", result['prize_position'])
        
        if result.get('list_year'):
            st.info(f"List Year: {result['list_year']}")
    else:
        st.info("🔄 Wait for the next draw - No prize found for this number in the selected time range.")

def display_multiple_results(results, denomination, is_series=False):
    """Display results for multiple bond checks"""
    winning_results = [r for r in results if r['won']]
    
    st.subheader(f"Results Summary")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Checked", len(results))
    
    with col2:
        st.metric("Winners Found", len(winning_results))
    
    with col3:
        total_winnings = sum(r['prize_amount'] for r in winning_results)
        st.metric("Total Winnings", f"{total_winnings:,} PKR")
    
    if winning_results:
        st.success(f"🎉 Found {len(winning_results)} winning bonds!")
        
        # Create DataFrame for winning results
        df_data = []
        for result in winning_results:
            df_data.append({
                'Bond Number': result['bond_number'],
                'Prize Amount (PKR)': f"{result['prize_amount']:,}",
                'Prize Position': result['prize_position'],
                'Draw Number': result['draw_number'],
                'Draw Date': result['draw_date'],
                'List Year': result.get('list_year', 'N/A')
            })
        
        df = pd.DataFrame(df_data)
        st.dataframe(df, use_container_width=True)
        
        # Download button for results
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download Results as CSV",
            data=csv,
            file_name=f"prize_bond_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    else:
        st.info("🔄 No prizes found for the checked numbers in the selected time range. Wait for the next draw!")

def show_manual_import():
    """Manual import functionality for prize bond data"""
    st.subheader("Manual Data Import")
    st.info("Import prize bond data from JSON, TXT, or PDF files")
    
    # File upload section
    uploaded_file = st.file_uploader(
        "Choose a file to import",
        type=['json', 'txt', 'pdf'],
        key="manual_import_file"
    )
    
    if uploaded_file is not None:
        st.success(f"File uploaded: {uploaded_file.name}")
        
        # Display file info
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**File size:** {uploaded_file.size} bytes")
        with col2:
            st.write(f"**File type:** {uploaded_file.type}")
        
        # Manual entry form
        st.subheader("Enter Prize Bond Details")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            manual_denomination = st.selectbox(
                "Prize Bond Denomination (PKR):",
                [100, 200, 750, 1500, 7500, 15000, 25000, 40000],
                key="manual_denomination"
            )
        
        with col2:
            manual_draw_number = st.text_input(
                "Draw Number:",
                placeholder="e.g., 100-001-2024",
                key="manual_draw_number"
            )
        
        with col3:
            manual_draw_date = st.date_input(
                "Draw Date:",
                value=datetime.now().date(),
                key="manual_draw_date"
            )
        
        # Prize details
        st.subheader("Prize Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            prize_position = st.selectbox(
                "Prize Position:",
                ["1st Prize", "2nd Prize", "3rd Prize", "Consolation Prize"],
                key="manual_prize_position"
            )
        
        with col2:
            prize_amount = st.number_input(
                "Prize Amount (PKR):",
                min_value=0,
                value=0,
                step=1000,
                key="manual_prize_amount"
            )
        
        # Process file content
        if st.button("Process File and Import", type="primary"):
            if manual_draw_number and prize_amount > 0:
                with st.spinner("Processing file and importing data..."):
                    try:
                        bond_numbers = extract_bond_numbers_from_file(uploaded_file)
                        
                        if bond_numbers:
                            st.success(f"Found {len(bond_numbers)} bond numbers in file")
                            
                            # Create data records
                            import_data = []
                            for bond_number in bond_numbers:
                                import_data.append({
                                    'draw_number': manual_draw_number,
                                    'draw_date': manual_draw_date.strftime('%Y-%m-%d'),
                                    'denomination': manual_denomination,
                                    'bond_number': bond_number,
                                    'prize_amount': int(prize_amount),
                                    'prize_position': prize_position,
                                    'list_year': str(manual_draw_date.year)
                                })
                            
                            # Import to database
                            success = st.session_state.db_manager.insert_draw_data(import_data)
                            
                            if success:
                                st.success(f"Successfully imported {len(import_data)} records!")
                                
                                # Show imported data preview
                                st.subheader("Imported Data Preview")
                                preview_df = pd.DataFrame(import_data[:10])  # Show first 10 records
                                st.dataframe(preview_df, use_container_width=True)
                                
                                if len(import_data) > 10:
                                    st.info(f"Showing first 10 records. Total imported: {len(import_data)}")
                                
                                st.rerun()
                            else:
                                st.error("Failed to import data. Please check your file format.")
                        else:
                            st.error("No valid bond numbers found in the file")
                    except Exception as e:
                        st.error(f"Error processing file: {str(e)}")
            else:
                st.error("Please fill in all required fields (Draw Number and Prize Amount)")

def show_data_management():
    st.header("Data Management")
    
    tab1, tab2, tab3, tab4 = st.tabs(["Import Data", "Manual Import", "Database Status", "Clear Data"])
    
    with tab1:
        st.subheader("Import Historical Data")
        st.info("Import last 5 years of prize bond draw data into the database")
        
        denomination_import = st.selectbox(
            "Select denomination to import:",
            [100, 200, 750, 1500, 7500, 15000, 25000, 40000],
            key="import_denomination"
        )
        
        if st.button("Import Data", type="primary"):
            with st.spinner("Importing data... This may take a few minutes..."):
                success = st.session_state.data_importer.import_sample_data(denomination_import)
                if success:
                    st.success("Data imported successfully!")
                    st.rerun()
                else:
                    st.error("Failed to import data. Please try again.")
    
    with tab2:
        show_manual_import()
    
    with tab3:
        st.subheader("Database Status")
        
        stats = st.session_state.db_manager.get_database_stats()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Records", stats['total_records'])
        
        with col2:
            st.metric("Denominations", stats['denominations_count'])
        
        with col3:
            if stats['date_range']:
                st.metric("Date Range", f"{stats['date_range']['earliest']} to {stats['date_range']['latest']}")
        
        # Show records by denomination
        if stats['by_denomination']:
            st.subheader("Records by Denomination")
            denom_df = pd.DataFrame.from_dict(stats['by_denomination'], orient='index', columns=['Records'])
            denom_df.index.name = 'Denomination (PKR)'
            denom_df.reset_index(inplace=True)
            st.dataframe(denom_df, use_container_width=True)
    
    with tab4:
        st.subheader("Clear Database")
        st.warning("⚠️ This action will delete all data from the database!")
        
        if st.button("Clear All Data", type="secondary"):
            if st.button("Confirm Clear", type="primary"):
                st.session_state.db_manager.clear_all_data()
                st.success("Database cleared successfully!")
                st.rerun()

def extract_bond_numbers_from_file(uploaded_file):
    """Extract bond numbers from uploaded file based on file type"""
    bond_numbers = []
    
    try:
        file_extension = uploaded_file.name.split('.')[-1].lower()
        
        if file_extension == 'json':
            # Parse JSON file
            content = uploaded_file.read().decode('utf-8')
            data = json.loads(content)
            
            # Handle different JSON structures
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, str) and validate_bond_number_format(item):
                        bond_numbers.append(clean_bond_number(item))
                    elif isinstance(item, dict):
                        # Look for bond number fields
                        for key, value in item.items():
                            if key.lower() in ['bond_number', 'number', 'bond', 'bondnumber']:
                                if validate_bond_number_format(str(value)):
                                    bond_numbers.append(clean_bond_number(str(value)))
            elif isinstance(data, dict):
                # Handle dictionary format
                for key, value in data.items():
                    if isinstance(value, list):
                        for item in value:
                            if validate_bond_number_format(str(item)):
                                bond_numbers.append(clean_bond_number(str(item)))
                    elif validate_bond_number_format(str(value)):
                        bond_numbers.append(clean_bond_number(str(value)))
        
        elif file_extension == 'txt':
            # Parse text file
            content = uploaded_file.read().decode('utf-8')
            lines = content.split('\n')
            
            for line in lines:
                # Extract all 6-digit numbers from each line
                numbers = re.findall(r'\b\d{6}\b', line)
                for num in numbers:
                    if validate_bond_number_format(num):
                        bond_numbers.append(clean_bond_number(num))
        
        elif file_extension == 'pdf':
            # Parse PDF file
            try:
                pdf_reader = PyPDF2.PdfReader(uploaded_file)
                text_content = ""
                
                for page in pdf_reader.pages:
                    text_content += page.extract_text() + "\n"
                
                # Extract 6-digit numbers from text
                numbers = re.findall(r'\b\d{6}\b', text_content)
                for num in numbers:
                    if validate_bond_number_format(num):
                        bond_numbers.append(clean_bond_number(num))
            
            except Exception as pdf_error:
                st.error(f"Error reading PDF: {str(pdf_error)}")
                return []
        
        # Remove duplicates while preserving order
        seen = set()
        unique_numbers = []
        for num in bond_numbers:
            if num not in seen:
                seen.add(num)
                unique_numbers.append(num)
        
        return unique_numbers
    
    except Exception as e:
        st.error(f"Error extracting numbers from file: {str(e)}")
        return []

def validate_bond_number_format(number_str):
    """Validate if string contains a valid 6-digit bond number"""
    if not number_str:
        return False
    
    clean_num = re.sub(r'[^\d]', '', str(number_str))
    return len(clean_num) == 6 and clean_num.isdigit()

def clean_bond_number(number_str):
    """Clean and format bond number to 6 digits"""
    clean_num = re.sub(r'[^\d]', '', str(number_str))
    return clean_num.zfill(6)

def show_statistics():
    st.header("Prize Bond Statistics")
    
    stats = st.session_state.db_manager.get_detailed_stats()
    
    if stats['total_records'] > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Prize Distribution")
            if stats['prize_distribution']:
                prize_df = pd.DataFrame.from_dict(stats['prize_distribution'], orient='index', columns=['Frequency'])
                prize_df.index.name = 'Prize Amount (PKR)'
                prize_df.reset_index(inplace=True)
                prize_df['Prize Amount (PKR)'] = prize_df['Prize Amount (PKR)'].apply(lambda x: f"{x:,}")
                st.dataframe(prize_df, use_container_width=True)
        
        with col2:
            st.subheader("Recent Draws")
            if stats['recent_draws']:
                recent_df = pd.DataFrame(stats['recent_draws'])
                recent_df['draw_date'] = pd.to_datetime(recent_df['draw_date']).dt.strftime('%Y-%m-%d')
                st.dataframe(recent_df, use_container_width=True)
        
        st.subheader("Monthly Draw Frequency")
        if stats['monthly_frequency']:
            monthly_df = pd.DataFrame.from_dict(stats['monthly_frequency'], orient='index', columns=['Draws'])
            monthly_df.index.name = 'Month'
            st.bar_chart(monthly_df)
    else:
        st.info("No data available. Please import data first.")

if __name__ == "__main__":
    main()
