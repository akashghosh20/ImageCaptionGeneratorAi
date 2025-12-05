# Quick Setup Guide

## Prerequisites
- Node.js (v14+)
- Python 3.8+
- npm/yarn
- Trained model files

## Step-by-Step Setup

### 1. Save Your Trained Model

After training in `model.ipynb`, add this cell to save model artifacts:

```python
import os
import pickle

# Create models directory
os.makedirs('models', exist_ok=True)

# Save model
model.save('models/image_caption_model.h5')
print("✅ Model saved")

# Save tokenizer
with open('models/tokenizer.pkl', 'wb') as f:
    pickle.dump(tokenizer, f)
print("✅ Tokenizer saved")

# Save max_length
with open('models/max_length.txt', 'w') as f:
    f.write(str(max_len))
print("✅ Max length saved")
```

### 2. Install Backend Dependencies

```bash
cd backend
npm install
```

### 3. Install Python API Dependencies

```bash
cd python-api
pip install -r requirements.txt
```

### 4. Install Frontend Dependencies

```bash
cd frontend
npm install
```

### 5. Start All Services

**Terminal 1 - Python API:**
```bash
cd python-api
python app.py
```

**Terminal 2 - Backend:**
```bash
cd backend
npm start
```

**Terminal 3 - Frontend:**
```bash
cd frontend
npm start
```

### 6. Open Application

Navigate to `http://localhost:3000` in your browser.

## Troubleshooting

- **Model not loading**: Ensure `models/` folder exists with all three files
- **Port conflicts**: Change ports in `.env` files
- **CORS errors**: Check Flask CORS is enabled
- **File upload fails**: Verify file size < 10MB


