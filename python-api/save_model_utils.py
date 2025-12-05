"""
Utility script to save the trained model, tokenizer, and max_length
Run this after training your model in the notebook
"""
import pickle
import os

def save_model_artifacts(model, tokenizer, max_length, model_dir='../models'):
    """
    Save model artifacts for use in the Flask API
    
    Args:
        model: Trained Keras model
        tokenizer: Fitted Tokenizer object
        max_length: Maximum caption length (integer)
        model_dir: Directory to save artifacts
    """
    # Create models directory if it doesn't exist
    os.makedirs(model_dir, exist_ok=True)
    
    # Save model
    model_path = os.path.join(model_dir, 'image_caption_model.h5')
    model.save(model_path)
    print(f"Model saved to {model_path}")
    
    # Save tokenizer
    tokenizer_path = os.path.join(model_dir, 'tokenizer.pkl')
    with open(tokenizer_path, 'wb') as f:
        pickle.dump(tokenizer, f)
    print(f"Tokenizer saved to {tokenizer_path}")
    
    # Save max_length
    max_length_path = os.path.join(model_dir, 'max_length.txt')
    with open(max_length_path, 'w') as f:
        f.write(str(max_length))
    print(f"Max length saved to {max_length_path}")
    
    print("\n✅ All model artifacts saved successfully!")
    print("You can now start the Flask API server.")


