"""
Test script for CSV import endpoint.
"""
import requests
import os


def test_csv_import():
    """Test the fiscal data CSV import endpoint."""
    
    print("=" * 80)
    print("Testing CSV Import Endpoint")
    print("=" * 80)
    
    base_url = "http://localhost:8000/api/v1"
    
    # First, get the district ID
    print("\n📋 Getting district information...")
    try:
        health_response = requests.get(f"{base_url}/db/health")
        if health_response.status_code == 200:
            print("✓ Database is healthy")
        else:
            print("❌ Database health check failed")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure it's running on port 8000")
        return
    
    # Download template first
    print("\n📥 Downloading CSV template...")
    try:
        template_response = requests.get(f"{base_url}/import/template/fiscal-data")
        if template_response.status_code == 200:
            print("✓ Template downloaded successfully")
            print(f"   Content preview:\n{template_response.text[:200]}...")
        else:
            print(f"❌ Template download failed: {template_response.status_code}")
    except Exception as e:
        print(f"❌ Error downloading template: {e}")
    
    # Test CSV import
    print("\n📤 Uploading test fiscal data CSV...")
    
    csv_file_path = "test_fiscal_data.csv"
    
    if not os.path.exists(csv_file_path):
        print(f"❌ CSV file not found: {csv_file_path}")
        return
    
    # We need to find the district ID - let's use "Sample County"
    district_name = "Sample County"
    
    try:
        with open(csv_file_path, 'rb') as csv_file:
            files = {'file': ('test_fiscal_data.csv', csv_file, 'text/csv')}
            data = {
                'district_id': district_name,  # Can use name or ID
                'overwrite_existing': 'false',
                'mark_as_actual': 'true',
                'user_id': 'test_user@example.com'
            }
            
            response = requests.post(
                f"{base_url}/import/fiscal-data",
                files=files,
                data=data
            )
            
            print(f"\n📊 Import Response (Status {response.status_code}):")
            print("-" * 80)
            
            if response.status_code == 200:
                result = response.json()
                print(f"✓ Success: {result['success']}")
                print(f"  Message: {result['message']}")
                print(f"  Rows processed: {result['rows_processed']}")
                print(f"  Rows imported: {result['rows_imported']}")
                print(f"  Rows skipped: {result['rows_skipped']}")
                print(f"  Imported years: {result['imported_years']}")
                
                if result['errors']:
                    print(f"\n⚠️  Errors ({len(result['errors'])}):")
                    for error in result['errors']:
                        print(f"  Row {error['row_number']}: {error['error']}")
            else:
                print(f"❌ Import failed")
                print(f"  Response: {response.text}")
    
    except Exception as e:
        print(f"❌ Error during import: {e}")
        import traceback
        traceback.print_exc()
    
    # Test with overwrite
    print("\n\n🔄 Testing overwrite mode...")
    try:
        with open(csv_file_path, 'rb') as csv_file:
            files = {'file': ('test_fiscal_data.csv', csv_file, 'text/csv')}
            data = {
                'district_id': district_name,
                'overwrite_existing': 'true',  # Enable overwrite
                'mark_as_actual': 'true',
                'user_id': 'test_user@example.com'
            }
            
            response = requests.post(
                f"{base_url}/import/fiscal-data",
                files=files,
                data=data
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✓ Overwrite successful")
                print(f"  Rows imported: {result['rows_imported']}")
                print(f"  Rows skipped: {result['rows_skipped']}")
            else:
                print(f"❌ Overwrite failed: {response.status_code}")
    
    except Exception as e:
        print(f"❌ Error during overwrite test: {e}")
    
    print("\n" + "=" * 80)
    print("✅ CSV Import tests completed")
    print("=" * 80)


if __name__ == "__main__":
    test_csv_import()
