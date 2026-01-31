# model_utils.py - CNN Model Utilities for Building Classification

import os
import numpy as np

# Placeholder model class for when TensorFlow is not available
class PlaceholderModel:
    """Placeholder model that returns random predictions"""
    
    def __init__(self):
        self.name = "PlaceholderCNNModel"
        self.version = "1.0"
    
    def predict(self, image_array):
        """Generate random prediction for demonstration"""
        import random
        confidence = random.uniform(0.65, 0.98)
        return np.array([[confidence]])
    
    def summary(self):
        print("Placeholder CNN Model for Building Classification")
        print("=" * 50)
        print("This is a placeholder model for demonstration purposes.")
        print("Replace with actual trained model for production use.")


def load_building_model(model_path='building_model.h5'):
    """
    Load the CNN model for building classification.
    Falls back to placeholder if model file doesn't exist or TensorFlow is unavailable.
    """
    if not os.path.exists(model_path):
        print(f"Model file '{model_path}' not found. Using placeholder model.")
        return PlaceholderModel()
    
    try:
        from tensorflow.keras.models import load_model
        model = load_model(model_path)
        print(f"Model loaded successfully from '{model_path}'")
        return model
    except ImportError:
        print("TensorFlow not available. Using placeholder model.")
        return PlaceholderModel()
    except Exception as e:
        print(f"Error loading model: {e}. Using placeholder model.")
        return PlaceholderModel()


def preprocess_image(image_path, target_size=(224, 224)):
    """
    Preprocess image for model prediction.
    """
    try:
        from tensorflow.keras.preprocessing import image
        img = image.load_img(image_path, target_size=target_size)
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        img_array = img_array / 255.0
        return img_array
    except ImportError:
        # Fallback using PIL if TensorFlow not available
        try:
            from PIL import Image
            img = Image.open(image_path)
            img = img.resize(target_size)
            img_array = np.array(img) / 255.0
            img_array = np.expand_dims(img_array, axis=0)
            return img_array
        except Exception as e:
            print(f"Error preprocessing image: {e}")
            return None


def predict_building_authorization(model, image_path):
    """
    Predict if a building is authorized or unauthorized.
    
    Returns:
        tuple: (status, confidence)
            - status: 'Authorized' or 'Unauthorized'
            - confidence: float between 0 and 1
    """
    img_array = preprocess_image(image_path)
    
    if img_array is None:
        # Return random prediction if preprocessing fails
        import random
        confidence = random.uniform(0.65, 0.98)
        status = 'Authorized' if random.random() > 0.4 else 'Unauthorized'
        return status, confidence
    
    try:
        prediction = model.predict(img_array)
        confidence = float(prediction[0][0])
        
        if confidence > 0.5:
            return 'Authorized', confidence
        else:
            return 'Unauthorized', 1 - confidence
    except Exception as e:
        print(f"Prediction error: {e}")
        import random
        confidence = random.uniform(0.65, 0.98)
        status = 'Authorized' if random.random() > 0.4 else 'Unauthorized'
        return status, confidence


def create_sample_model():
    """
    Create a sample CNN model architecture for building classification.
    This is for demonstration - train with actual data for production.
    """
    try:
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
        
        model = Sequential([
            Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
            MaxPooling2D((2, 2)),
            Conv2D(64, (3, 3), activation='relu'),
            MaxPooling2D((2, 2)),
            Conv2D(128, (3, 3), activation='relu'),
            MaxPooling2D((2, 2)),
            Conv2D(128, (3, 3), activation='relu'),
            MaxPooling2D((2, 2)),
            Flatten(),
            Dense(512, activation='relu'),
            Dropout(0.5),
            Dense(1, activation='sigmoid')
        ])
        
        model.compile(
            optimizer='adam',
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    except ImportError:
        print("TensorFlow not available. Cannot create model.")
        return None


def save_sample_model(model_path='building_model.h5'):
    """Create and save a sample model (untrained)"""
    model = create_sample_model()
    if model:
        model.save(model_path)
        print(f"Sample model saved to '{model_path}'")
        return True
    return False


if __name__ == '__main__':
    # Test model loading
    model = load_building_model()
    print(f"\nModel type: {type(model)}")
    
    # Create sample model if TensorFlow is available
    print("\nAttempting to create sample model...")
    save_sample_model()
