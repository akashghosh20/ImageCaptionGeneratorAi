"""
Copy this code into a new cell in your model.ipynb notebook
after training your model to save all artifacts needed for the web app.
"""

# Save Model Artifacts for Web Application
import os
import pickle

# Create models directory if it doesn't exist
os.makedirs('models', exist_ok=True)

# Save the trained model
model.save('models/image_caption_model.h5')
print("✅ Model saved to models/image_caption_model.h5")

# Save the tokenizer
with open('models/tokenizer.pkl', 'wb') as f:
    pickle.dump(tokenizer, f)
print("✅ Tokenizer saved to models/tokenizer.pkl")

# Save max_length
with open('models/max_length.txt', 'w') as f:
    f.write(str(max_len))
print("✅ Max length saved to models/max_length.txt")

print("\n🎉 All model artifacts saved successfully!")
print("You can now start the web application servers.")

