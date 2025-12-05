import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [image, setImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const [caption, setCaption] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleImageSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (file.size > 10 * 1024 * 1024) {
        setError('Image size must be less than 10MB');
        return;
      }
      setImage(file);
      setPreview(URL.createObjectURL(file));
      setCaption('');
      setError('');
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
      if (file.size > 10 * 1024 * 1024) {
        setError('Image size must be less than 10MB');
        return;
      }
      setImage(file);
      setPreview(URL.createObjectURL(file));
      setCaption('');
      setError('');
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const handleGenerateCaption = async () => {
    if (!image) {
      setError('Please select an image first');
      return;
    }

    setLoading(true);
    setError('');
    setCaption('');

    try {
      const formData = new FormData();
      formData.append('image', image);

      const response = await axios.post(`${API_URL}/api/predict`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      if (response.data.success) {
        setCaption(response.data.caption);
      } else {
        setError('Failed to generate caption');
      }
    } catch (err) {
      console.error('Error:', err);
      setError(
        err.response?.data?.message || 
        'Failed to generate caption. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setImage(null);
    setPreview(null);
    setCaption('');
    setError('');
    // Reset file input
    const fileInput = document.getElementById('image-input');
    if (fileInput) fileInput.value = '';
  };

  return (
    <div className="App">
      <div className="container">
        <header className="header">
          <h1 className="title">
            <span className="icon">🖼️</span>
            Image Caption Generator
          </h1>
          <p className="subtitle">
            Powered by Deep Learning & AI
          </p>
        </header>

        <main className="main-content">
          <div className="upload-section">
            <div
              className="drop-zone"
              onDrop={handleDrop}
              onDragOver={handleDragOver}
            >
              {preview ? (
                <div className="image-preview">
                  <img src={preview} alt="Preview" />
                  <button className="change-image-btn" onClick={handleReset}>
                    Change Image
                  </button>
                </div>
              ) : (
                <div className="drop-zone-content">
                  <div className="upload-icon">📤</div>
                  <p className="drop-zone-text">
                    Drag & drop an image here, or click to select
                  </p>
                  <input
                    id="image-input"
                    type="file"
                    accept="image/*"
                    onChange={handleImageSelect}
                    className="file-input"
                  />
                  <label htmlFor="image-input" className="file-label">
                    Choose File
                  </label>
                </div>
              )}
            </div>

            <div className="actions">
              <button
                className="btn btn-primary"
                onClick={handleGenerateCaption}
                disabled={!image || loading}
              >
                {loading ? (
                  <>
                    <span className="spinner"></span>
                    Generating...
                  </>
                ) : (
                  <>
                    <span>✨</span>
                    Generate Caption
                  </>
                )}
              </button>
              {image && (
                <button className="btn btn-secondary" onClick={handleReset}>
                  Reset
                </button>
              )}
            </div>
          </div>

          {error && (
            <div className="error-message">
              <span className="error-icon">⚠️</span>
              {error}
            </div>
          )}

          {caption && (
            <div className="caption-section">
              <h2 className="caption-title">Generated Caption</h2>
              <div className="caption-box">
                <p className="caption-text">{caption}</p>
              </div>
              <button
                className="btn btn-copy"
                onClick={() => {
                  navigator.clipboard.writeText(caption);
                  alert('Caption copied to clipboard!');
                }}
              >
                📋 Copy Caption
              </button>
            </div>
          )}
        </main>

        <footer className="footer">
          <p>Built with React, Express, TensorFlow & Keras</p>
        </footer>
      </div>
    </div>
  );
}

export default App;

