const { useState, useRef } = React;

const VirtualTryOnApp = () => {
  const [userImage, setUserImage] = useState(null);
  const [clothImage, setClothImage] = useState(null);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const userFileRef = useRef(null);
  const clothFileRef = useRef(null);

  const API_BASE_URL = 'http://localhost:8000';

  const handleImageUpload = (file, type) => {
    if (file && file.type.startsWith('image/')) {
      const reader = new FileReader();
      reader.onload = (e) => {
        if (type === 'user') {
          setUserImage(e.target.result);
        } else {
          setClothImage(e.target.result);
        }
      };
      reader.readAsDataURL(file);
    }
  };

  const generateTryOn = async () => {
    if (!userImage || !clothImage) {
      setError('Please upload both user and clothing images');
      return;
    }

    setLoading(true);
    setError(null);
    setResults([]);

    try {
      // Convert base64 to blob
      const userBlob = await fetch(userImage).then(r => r.blob());
      const clothBlob = await fetch(clothImage).then(r => r.blob());

      const formData = new FormData();
      formData.append('user_image', userBlob, 'user.jpg');
      formData.append('cloth_image', clothBlob, 'cloth.jpg');

      const response = await fetch(`${API_BASE_URL}/api/v1/generate-tryon`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Failed to generate try-on images');
      }

      const data = await response.json();
      setResults(data.results || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const downloadImage = (imageUrl, index) => {
    const link = document.createElement('a');
    link.href = imageUrl;
    link.download = `try-on-result-${index + 1}.jpg`;
    link.click();
  };

  return (
    <div className="w-96 p-4 bg-white">
      <h1 className="text-2xl font-bold text-center mb-6 text-gray-800">
        Virtual Try-On
      </h1>

      {/* User Image Upload */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Upload Your Photo
        </label>
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-4 text-center">
          {userImage ? (
            <div className="space-y-2">
              <img src={userImage} alt="User" className="w-32 h-32 object-cover mx-auto rounded" />
              <button
                onClick={() => setUserImage(null)}
                className="text-red-500 text-sm hover:underline"
              >
                Remove
              </button>
            </div>
          ) : (
            <div>
              <input
                ref={userFileRef}
                type="file"
                accept="image/*"
                onChange={(e) => handleImageUpload(e.target.files[0], 'user')}
                className="hidden"
              />
              <button
                onClick={() => userFileRef.current?.click()}
                className="text-blue-500 hover:underline"
              >
                Click to upload your photo
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Clothing Image Upload */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Upload Clothing/Accessory
        </label>
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-4 text-center">
          {clothImage ? (
            <div className="space-y-2">
              <img src={clothImage} alt="Clothing" className="w-32 h-32 object-cover mx-auto rounded" />
              <button
                onClick={() => setClothImage(null)}
                className="text-red-500 text-sm hover:underline"
              >
                Remove
              </button>
            </div>
          ) : (
            <div>
              <input
                ref={clothFileRef}
                type="file"
                accept="image/*"
                onChange={(e) => handleImageUpload(e.target.files[0], 'cloth')}
                className="hidden"
              />
              <button
                onClick={() => clothFileRef.current?.click()}
                className="text-blue-500 hover:underline"
              >
                Click to upload clothing
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Generate Button */}
      <button
        onClick={generateTryOn}
        disabled={loading || !userImage || !clothImage}
        className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed mb-4"
      >
        {loading ? 'Generating...' : 'Generate Try-On'}
      </button>

      {/* Error Display */}
      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
          {error}
        </div>
      )}

      {/* Results Display */}
      {results.length > 0 && (
        <div className="mt-4">
          <h3 className="text-lg font-semibold mb-3">Generated Results</h3>
          <div className="grid grid-cols-2 gap-2">
            {results.map((result, index) => (
              <div key={index} className="relative group">
                <img
                  src={result.url}
                  alt={`Try-on result ${index + 1}`}
                  className="w-full h-32 object-cover rounded"
                />
                <button
                  onClick={() => downloadImage(result.url, index)}
                  className="absolute top-1 right-1 bg-black bg-opacity-50 text-white p-1 rounded opacity-0 group-hover:opacity-100 transition-opacity"
                >
                  ↓
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

ReactDOM.render(<VirtualTryOnApp />, document.getElementById('root'));
