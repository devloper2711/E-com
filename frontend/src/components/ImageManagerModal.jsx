import React, { useState } from 'react';
import { Upload, Link as LinkIcon, Trash2, Star, Check, AlertCircle, ArrowUp, ArrowDown } from 'lucide-react';
import api, { resolveMediaUrl, handleImageError } from '../api/axios';

const ImageManagerModal = ({ product, isOpen, onClose, onImagesUpdated }) => {
  const [uploadMode, setUploadMode] = useState('url'); // 'url' or 'file'
  const [imageUrl, setImageUrl] = useState('');
  const [imageFile, setImageFile] = useState(null);
  const [altText, setAltText] = useState(product?.name || '');
  const [isPrimary, setIsPrimary] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const [successMsg, setSuccessMsg] = useState('');

  if (!isOpen || !product) return null;

  const handleUpload = async (e) => {
    e.preventDefault();
    setErrorMsg('');
    setSuccessMsg('');
    setUploading(true);

    try {
      const formData = new FormData();
      if (uploadMode === 'file') {
        if (!imageFile) {
          setErrorMsg('Please select an image file to upload.');
          setUploading(false);
          return;
        }
        formData.append('image_file', imageFile);
      } else {
        if (!imageUrl.trim()) {
          setErrorMsg('Please enter a valid image URL.');
          setUploading(false);
          return;
        }
        formData.append('image_url', imageUrl.trim());
      }

      formData.append('alt_text', altText || product.name);
      formData.append('is_primary', isPrimary ? 'true' : 'false');

      await api.post(`products/admin/${product.id}/upload-image/`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });

      setSuccessMsg('Image added successfully!');
      setImageUrl('');
      setImageFile(null);
      setIsPrimary(false);
      if (onImagesUpdated) onImagesUpdated();
    } catch (err) {
      setErrorMsg(err.response?.data?.error || 'Failed to upload image');
    } finally {
      setUploading(false);
    }
  };

  const handleSetPrimary = async (imgId) => {
    try {
      await api.put(`products/admin/${product.id}/images/${imgId}/`, { is_primary: true });
      if (onImagesUpdated) onImagesUpdated();
    } catch {
      alert('Failed to set primary image');
    }
  };

  const handleDeleteImage = async (imgId) => {
    if (!window.confirm('Delete this product image?')) return;
    try {
      await api.delete(`products/admin/${product.id}/images/${imgId}/`);
      if (onImagesUpdated) onImagesUpdated();
    } catch {
      alert('Failed to delete image');
    }
  };

  const handleReorder = async (img, newOrder) => {
    try {
      await api.put(`products/admin/${product.id}/images/${img.id}/`, { display_order: Math.max(0, newOrder) });
      if (onImagesUpdated) onImagesUpdated();
    } catch {
      alert('Failed to reorder image');
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
      <div className="bg-white rounded-3xl max-w-3xl w-full p-6 sm:p-8 space-y-6 shadow-2xl max-h-[90vh] overflow-y-auto">
        <div className="flex justify-between items-center pb-3 border-b border-slate-200">
          <div>
            <h2 className="text-lg font-black text-slate-900">Manage Product Gallery</h2>
            <p className="text-xs text-slate-500 font-medium truncate max-w-md">{product.name} (SKU: {product.sku})</p>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-700 text-xl font-bold">
            ✕
          </button>
        </div>

        {errorMsg && (
          <div className="p-3 bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold rounded-xl flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-rose-600 flex-shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}

        {successMsg && (
          <div className="p-3 bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold rounded-xl flex items-center gap-2">
            <Check className="w-4 h-4 text-emerald-600 flex-shrink-0" />
            <span>{successMsg}</span>
          </div>
        )}

        {/* Existing Gallery Grid */}
        <div className="space-y-2">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700">
            Current Images ({product.images?.length || 0})
          </h3>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            {product.images?.map((img, idx) => (
              <div
                key={img.id}
                className={`relative group bg-slate-50 rounded-2xl p-2 border-2 transition overflow-hidden flex flex-col justify-between aspect-square ${
                  img.is_primary ? 'border-blue-600 shadow-md ring-2 ring-blue-100' : 'border-slate-200'
                }`}
              >
                <img
                  src={resolveMediaUrl(img.url || img.image_url)}
                  alt={img.alt_text}
                  onError={handleImageError}
                  className="w-full h-24 object-contain mx-auto"
                />

                <div className="flex items-center justify-between pt-1 border-t border-slate-200 text-[10px]">
                  <button
                    type="button"
                    onClick={() => handleSetPrimary(img.id)}
                    className={`flex items-center gap-0.5 px-1.5 py-0.5 rounded font-bold transition ${
                      img.is_primary ? 'bg-blue-600 text-white' : 'bg-slate-200 text-slate-700 hover:bg-blue-50'
                    }`}
                  >
                    <Star className="w-3 h-3 fill-current" />
                    <span>{img.is_primary ? 'Main' : 'Set'}</span>
                  </button>

                  <div className="flex items-center gap-0.5">
                    <button type="button" onClick={() => handleReorder(img, Math.max(0, idx - 1))} title="Move earlier" className="p-0.5 text-slate-500 hover:text-slate-900">
                      <ArrowUp className="w-3 h-3" />
                    </button>
                    <button type="button" onClick={() => handleReorder(img, idx + 1)} title="Move later" className="p-0.5 text-slate-500 hover:text-slate-900">
                      <ArrowDown className="w-3 h-3" />
                    </button>
                    <button
                      type="button"
                      onClick={() => handleDeleteImage(img.id)}
                      className="p-0.5 text-slate-400 hover:text-rose-600 transition"
                      title="Delete Image"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Upload Form */}
        <div className="bg-slate-50 rounded-2xl p-5 border border-slate-200 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">Add New Image</h3>
            <div className="flex space-x-2">
              <button
                type="button"
                onClick={() => setUploadMode('url')}
                className={`px-3 py-1 text-xs font-bold rounded-lg transition ${
                  uploadMode === 'url' ? 'bg-blue-600 text-white' : 'bg-white text-slate-600 border'
                }`}
              >
                <LinkIcon className="w-3 h-3 inline mr-1" /> Web URL
              </button>
              <button
                type="button"
                onClick={() => setUploadMode('file')}
                className={`px-3 py-1 text-xs font-bold rounded-lg transition ${
                  uploadMode === 'file' ? 'bg-blue-600 text-white' : 'bg-white text-slate-600 border'
                }`}
              >
                <Upload className="w-3 h-3 inline mr-1" /> File Upload
              </button>
            </div>
          </div>

          <form onSubmit={handleUpload} className="space-y-3">
            {uploadMode === 'url' ? (
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Image URL</label>
                <input
                  type="url"
                  placeholder="https://images.unsplash.com/photo-..."
                  value={imageUrl}
                  onChange={(e) => setImageUrl(e.target.value)}
                  className="w-full text-xs p-2.5 bg-white border border-slate-200 rounded-xl outline-none focus:border-blue-600"
                />
              </div>
            ) : (
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Upload File (JPEG, PNG, WebP — max 5MB)
                </label>
                <input
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  onChange={(e) => setImageFile(e.target.files[0])}
                  className="w-full text-xs p-2 bg-white border border-slate-200 rounded-xl outline-none focus:border-blue-600"
                />
              </div>
            )}

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Alt Text</label>
              <input
                type="text"
                placeholder="Product descriptive label"
                value={altText}
                onChange={(e) => setAltText(e.target.value)}
                className="w-full text-xs p-2.5 bg-white border border-slate-200 rounded-xl outline-none focus:border-blue-600"
              />
            </div>

            <label className="flex items-center space-x-2 text-xs font-semibold text-slate-800 cursor-pointer">
              <input
                type="checkbox"
                checked={isPrimary}
                onChange={(e) => setIsPrimary(e.target.checked)}
                className="rounded text-blue-600"
              />
              <span>Set as Main Primary Product Image</span>
            </label>

            <button
              type="submit"
              disabled={uploading}
              className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold shadow-md transition disabled:opacity-50"
            >
              {uploading ? 'Uploading...' : 'Upload & Attach Image'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default ImageManagerModal;
