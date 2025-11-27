import sqlite3
import os
import shutil

def clear_all_history():
    """Clear all prediction history and uploaded files"""
    
    # Connect to database
    conn = sqlite3.connect('kidney_cancer.db')
    cursor = conn.cursor()
    
    try:
        # Clear all predictions
        cursor.execute('DELETE FROM predictions')
        print(f"✅ Cleared {cursor.rowcount} prediction records")
        
        # Clear all uploaded images
        cursor.execute('DELETE FROM uploaded_images')
        print(f"✅ Cleared {cursor.rowcount} uploaded image records")
        
        # Commit changes
        conn.commit()
        print("✅ Database cleared successfully")
        
    except Exception as e:
        print(f"❌ Error clearing database: {e}")
        conn.rollback()
    finally:
        conn.close()
    
    # Clear uploaded test images
    test_dir = "static/tests"
    if os.path.exists(test_dir):
        try:
            # Remove all files in tests directory
            for filename in os.listdir(test_dir):
                file_path = os.path.join(test_dir, filename)
                if os.path.isfile(file_path):
                    os.remove(file_path)
                    print(f"✅ Deleted test file: {filename}")
            print("✅ All test files cleared")
        except Exception as e:
            print(f"❌ Error clearing test files: {e}")
    
    # Clear profile pictures
    profile_dir = "static/profiles"
    if os.path.exists(profile_dir):
        try:
            # Remove all files in profiles directory
            for filename in os.listdir(profile_dir):
                file_path = os.path.join(profile_dir, filename)
                if os.path.isfile(file_path):
                    os.remove(file_path)
                    print(f"✅ Deleted profile file: {filename}")
            print("✅ All profile files cleared")
        except Exception as e:
            print(f"❌ Error clearing profile files: {e}")
    
    print("\n🎉 All history has been cleared successfully!")
    print("📁 Test images, profile pictures, and database records removed")
    print("🔄 You can now start fresh with new uploads")

if __name__ == "__main__":
    print("🧹 Clearing all Kidney Cancer Detection history...")
    print("=" * 50)
    
    # Ask for confirmation
    response = input("Are you sure you want to clear ALL history? (yes/no): ")
    
    if response.lower() in ['yes', 'y']:
        clear_all_history()
    else:
        print("❌ Operation cancelled. No changes made.")
