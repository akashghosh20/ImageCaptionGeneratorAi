# Image Caption Generator - MERN Stack Application

A professional web application that generates captions for images using deep learning. Built with React frontend, Express backend, and Python Flask API for ML model inference.

## 🏗️ Project Structure

```
imageCaptionGenerator-main/
├── backend/              # Express.js API server
│   ├── server.js        # Main Express server
│   ├── package.json     # Node.js dependencies
│   └── uploads/         # Temporary image storage
├── frontend/            # React application
│   ├── src/
│   │   ├── App.js      # Main React component
│   │   ├── App.css     # Styles
│   │   └── index.js    # Entry point
│   └── package.json    # React dependencies
├── python-api/         # Flask API for ML model
│   ├── app.py          # Flask server
│   └── requirements.txt # Python dependencies
├── models/             # Trained model files (create this folder)
│   ├── image_caption_model.h5
│   ├── tokenizer.pkl
│   └── max_length.txt
└── model.ipynb         # Jupyter notebook for training
```

## 🚀 Setup Instructions

### Prerequisites

- Node.js (v14 or higher)
- Python 3.8+
- npm or yarn
- Trained model files (see below)

### Step 1: Train and Save the Model

1. Open `model.ipynb` in Jupyter Notebook
2. Run all cells to train the model
3. After training, add this code to save model artifacts:

```python
# Add this cell after training
from python_api.save_model_utils import save_model_artifacts

# Save model, tokenizer, and max_length
save_model_artifacts(model, tokenizer, max_len, model_dir='../models')
```

Or manually save:
```python
# Save model
model.save('models/image_caption_model.h5')

# Save tokenizer
import pickle
with open('models/tokenizer.pkl', 'wb') as f:
    pickle.dump(tokenizer, f)

# Save max_length
with open('models/max_length.txt', 'w') as f:
    f.write(str(max_len))
```

### Step 2: Setup Backend (Express)

```bash
cd backend
npm install
npm start
```

The backend will run on `http://localhost:5000`

### Step 3: Setup Python API (Flask)

```bash
cd python-api
pip install -r requirements.txt
python app.py
```

The Python API will run on `http://localhost:5001`

### Step 4: Setup Frontend (React)

```bash
cd frontend
npm install
npm start
```

The frontend will run on `http://localhost:3000`

## 📝 Environment Variables

### Backend (.env)
```
PORT=5000
PYTHON_API_URL=http://localhost:5001
```

### Frontend
Create `.env` file in frontend directory:
```
REACT_APP_API_URL=http://localhost:5000
```

## 🎯 Usage

1. Start all three servers (Backend, Python API, Frontend)
2. Open `http://localhost:3000` in your browser
3. Upload an image by clicking or dragging & dropping
4. Click "Generate Caption" button
5. View the generated caption

## 🔧 API Endpoints

### Backend (Express)
- `GET /api/health` - Health check
- `POST /api/predict` - Generate caption (multipart/form-data)
- `POST /api/predict-base64` - Generate caption (base64 image)

### Python API (Flask)
- `GET /health` - Health check
- `POST /predict` - Generate caption (file upload)
- `POST /predict-base64` - Generate caption (base64)

## 🛠️ Technologies Used

- **Frontend**: React, Axios, CSS3
- **Backend**: Node.js, Express, Multer
- **ML API**: Python, Flask, TensorFlow, Keras
- **Model**: InceptionV3 + LSTM

## 📦 Dependencies

### Backend
- express
- cors
- multer
- axios
- dotenv

### Frontend
- react
- react-dom
- axios
- react-dropzone

### Python API
- flask
- flask-cors
- tensorflow
- keras
- pillow
- numpy

## 🐛 Troubleshooting

1. **Model not found**: Make sure you've trained and saved the model files in the `models/` directory
2. **Port already in use**: Change ports in `.env` files
3. **CORS errors**: Ensure CORS is enabled in Flask API
4. **Image upload fails**: Check file size limits (10MB max)

## 📄 License

MIT License

## 👨‍💻 Author

Built with ❤️ for Image Caption Generation



