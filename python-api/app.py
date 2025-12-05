from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import tensorflow as tf
from tensorflow import keras
from keras.applications import InceptionV3
from keras.applications.inception_v3 import preprocess_input
from keras.preprocessing.image import load_img, img_to_array
from keras.preprocessing.sequence import pad_sequences
from PIL import Image
import io
import base64
import os
import pickle
import string

app = Flask(__name__)
CORS(app)

# Global variables for models
inception_model = None
caption_model = None
tokenizer = None
max_length = None

def load_models():
    """Load the trained models and tokenizer"""
    global inception_model, caption_model, tokenizer, max_length
    
    try:
        # Load InceptionV3 model for feature extraction
        print("Loading InceptionV3 model...")
        inception_model = InceptionV3(weights='imagenet')
        inception_model = keras.Model(inception_model.input, inception_model.layers[-2].output)
        
        # Load caption model - try .keras format first (more compatible), then .h5
        model_path_keras = os.path.join(os.path.dirname(__file__), '..', 'models', 'image_caption_model.keras')
        model_path_h5 = os.path.join(os.path.dirname(__file__), '..', 'models', 'image_caption_model.h5')
        
        model_path = None
        if os.path.exists(model_path_keras):
            model_path = model_path_keras
            print(f"Found .keras format model, using: {model_path}")
        elif os.path.exists(model_path_h5):
            model_path = model_path_h5
            print(f"Found .h5 format model, using: {model_path}")
        
        if model_path:
            print(f"Loading caption model from {model_path}...")
            import tensorflow as tf
            
            # Try multiple loading strategies
            caption_model = None
            load_success = False
            
            # Strategy 1: Use tf.keras with safe_mode=False (best for .keras files)
            if not load_success:
                try:
                    caption_model = tf.keras.models.load_model(
                        model_path,
                        compile=False,
                        safe_mode=False
                    )
                    load_success = True
                    print("✓ Model loaded with tf.keras (safe_mode=False)")
                except (TypeError, AttributeError) as e:
                    # safe_mode might not exist in this TensorFlow version
                    pass
                except Exception as e:
                    print(f"  Strategy 1 failed: {str(e)[:100]}")
            
            # Strategy 2: Use tf.keras without safe_mode
            if not load_success:
                try:
                    caption_model = tf.keras.models.load_model(
                        model_path,
                        compile=False
                    )
                    load_success = True
                    print("✓ Model loaded with tf.keras (basic)")
                except Exception as e:
                    print(f"  Strategy 2 failed: {str(e)[:100]}")
            
            # Strategy 3: Use keras.models with safe_mode=False
            if not load_success:
                try:
                    caption_model = keras.models.load_model(
                        model_path,
                        compile=False,
                        safe_mode=False
                    )
                    load_success = True
                    print("✓ Model loaded with keras (safe_mode=False)")
                except (TypeError, AttributeError):
                    pass
                except Exception as e:
                    print(f"  Strategy 3 failed: {str(e)[:100]}")
            
            # Strategy 4: Use keras.models basic
            if not load_success:
                try:
                    caption_model = keras.models.load_model(
                        model_path,
                        compile=False
                    )
                    load_success = True
                    print("✓ Model loaded with keras (basic)")
                except Exception as e:
                    print(f"  Strategy 4 failed: {str(e)[:100]}")
            
            if not load_success:
                print("\n❌ All loading strategies failed!")
                print("\nTroubleshooting steps:")
                print("1. Check TensorFlow version: python -c 'import tensorflow as tf; print(tf.__version__)'")
                print("2. Try upgrading: pip install --upgrade tensorflow")
                print("3. The .keras format should work - ensure it was saved correctly")
                print("4. You may need to retrain and save the model with the same TensorFlow version")
                return False
            
            # Recompile the model
            try:
                caption_model.compile(loss='categorical_crossentropy', optimizer='adam')
                print("✓ Model compiled successfully!")
            except Exception as e:
                print(f"Warning: Could not compile model: {e}")
                print("Model will be used without compilation (may affect performance)")
        else:
            print(f"Warning: Model not found!")
            print(f"  Checked: {model_path_keras}")
            print(f"  Checked: {model_path_h5}")
            print("Please train and save the model first.")
            return False
        
        # Load tokenizer
        tokenizer_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'tokenizer.pkl')
        if os.path.exists(tokenizer_path):
            print(f"Loading tokenizer from {tokenizer_path}...")
            with open(tokenizer_path, 'rb') as f:
                tokenizer = pickle.load(f)
        else:
            print(f"Warning: Tokenizer not found at {tokenizer_path}")
            return False
        
        # Load max_length
        max_length_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'max_length.txt')
        if os.path.exists(max_length_path):
            with open(max_length_path, 'r') as f:
                max_length = int(f.read().strip())
        else:
            max_length = 34  # Default value, adjust based on your training
        
        print("Models loaded successfully!")
        return True
        
    except Exception as e:
        print(f"Error loading models: {str(e)}")
        return False

def extract_features(image):
    """Extract features from image using InceptionV3"""
    try:
        # Check if inception_model is loaded
        if inception_model is None:
            print("Error: InceptionV3 model is not loaded!")
            return None
        
        # Convert image to RGB if needed (handles RGBA, P, etc.)
        if isinstance(image, Image.Image):
            # Convert to RGB if not already
            if image.mode != 'RGB':
                image = image.convert('RGB')
            image = image.resize((299, 299))
        else:
            image = Image.fromarray(image).convert('RGB').resize((299, 299))
        
        # Convert to array and preprocess
        image = img_to_array(image)
        image = np.expand_dims(image, axis=0)
        image = preprocess_input(image)
        
        # Extract features
        features = inception_model.predict(image, verbose=0)
        return features
        
    except Exception as e:
        import traceback
        print(f"Error extracting features: {str(e)}")
        print(f"Traceback: {traceback.format_exc()}")
        return None

def word_for_id(integer, tokenizer):
    """Convert integer to word using tokenizer"""
    for word, index in tokenizer.word_index.items():
        if index == integer:
            return word
    return None

def generate_caption(model, tokenizer, photo, max_length):
    """Generate caption for a photo"""
    try:
        # Start with startseq token
        in_text = 'startseq'
        
        # Generate caption word by word
        for i in range(max_length):
            # Encode input sequence
            sequence = tokenizer.texts_to_sequences([in_text])[0]
            # Pad sequence
            sequence = pad_sequences([sequence], maxlen=max_length)
            
            # Predict next word
            yhat = model.predict([photo, sequence], verbose=0)
            # Get index with highest probability
            yhat = np.argmax(yhat)
            
            # Convert integer to word
            word = word_for_id(yhat, tokenizer)
            
            # Stop if word not found or endseq reached
            if word is None or word == 'endseq':
                break
            
            # Append word to input
            in_text += ' ' + word
        
        # Remove startseq
        caption = in_text.replace('startseq', '').strip()
        return caption
        
    except Exception as e:
        print(f"Error generating caption: {str(e)}")
        return "Error generating caption"

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'Python ML API is running',
        'models_loaded': caption_model is not None
    })

@app.route('/predict', methods=['POST'])
def predict():
    """Predict caption from uploaded image file"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Load and process image
        image = Image.open(io.BytesIO(file.read()))
        
        # Extract features
        photo = extract_features(image)
        if photo is None:
            import traceback
            error_details = traceback.format_exc()
            print(f"Feature extraction failed. Details: {error_details}")
            return jsonify({
                'error': 'Failed to extract image features',
                'details': 'Check server logs for more information'
            }), 500
        
        # Generate caption
        caption = generate_caption(caption_model, tokenizer, photo, max_length)
        
        return jsonify({
            'success': True,
            'caption': caption,
            'confidence': None  # Can be added if model provides probabilities
        })
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Prediction error: {str(e)}")
        print(f"Traceback: {error_details}")
        return jsonify({
            'error': 'Prediction failed',
            'message': str(e)
        }), 500

@app.route('/predict-base64', methods=['POST'])
def predict_base64():
    """Predict caption from base64 encoded image"""
    try:
        data = request.get_json()
        if 'image' not in data:
            return jsonify({'error': 'No image data provided'}), 400
        
        # Decode base64 image
        image_data = data['image']
        if image_data.startswith('data:image'):
            # Remove data URL prefix if present
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Extract features
        photo = extract_features(image)
        if photo is None:
            import traceback
            error_details = traceback.format_exc()
            print(f"Feature extraction failed (base64). Details: {error_details}")
            return jsonify({
                'error': 'Failed to extract image features',
                'details': 'Check server logs for more information'
            }), 500
        
        # Generate caption
        caption = generate_caption(caption_model, tokenizer, photo, max_length)
        
        return jsonify({
            'success': True,
            'caption': caption,
            'confidence': None
        })
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Prediction error (base64): {str(e)}")
        print(f"Traceback: {error_details}")
        return jsonify({
            'error': 'Prediction failed',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    print("Initializing Image Caption Generator API...")
    
    # Load models on startup
    if load_models():
        port = int(os.environ.get('PORT', 5001))
        app.run(host='0.0.0.0', port=port, debug=False)
    else:
        print("Failed to load models. Please check model files.")
        print("Make sure you have:")
        print("  - models/image_caption_model.h5")
        print("  - models/tokenizer.pkl")
        print("  - models/max_length.txt")

