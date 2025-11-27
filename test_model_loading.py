import tensorflow as tf
from tensorflow.keras.models import load_model
import pickle
import numpy as np

def test_model_loading():
    try:
        print("Testing model loading...")
        
        # Test kidney.h5 model loading
        print("\n1. Testing kidney.h5 model:")
        model = load_model('kidney.h5')
        print("✓ kidney.h5 model loaded successfully")
        
        # Test kidneys.h5 model loading
        print("\n2. Testing kidneys.h5 model:")
        models = load_model('kidneys.h5')
        print("✓ kidneys.h5 model loaded successfully")
        
        # Test StandardScaler loading
        print("\n3. Testing StandardScaler:")
        sc = pickle.load(open('StandardScaler.pk', 'rb'))
        print("✓ StandardScaler loaded successfully")
        
        # Test model predictions
        print("\n4. Testing model predictions:")
        
        # Test kidney.h5 model with dummy image
        dummy_image = np.random.random((1, 200, 200, 3))
        prediction = model.predict(dummy_image)
        print("✓ kidney.h5 model prediction successful")
        
        # Test kidneys.h5 model with dummy data (18 features as expected by the model)
        dummy_data = np.random.random((1, 18))  # Updated to 18 features
        prediction = models.predict(sc.transform(dummy_data))
        print("✓ kidneys.h5 model prediction successful")
        
        print("\nAll tests passed successfully! Models are properly loaded and functional.")
        
    except Exception as e:
        print(f"\nError occurred: {str(e)}")
        print("\nPlease check:")
        print("1. All model files are present in the correct directory")
        print("2. You have the correct versions of TensorFlow and other dependencies installed")
        print("3. The model files are not corrupted")

if __name__ == "__main__":
    test_model_loading() 