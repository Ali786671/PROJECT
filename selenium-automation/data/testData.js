const CROPS_CATALOG_SAMPLE = [
  'rice', 'maize', 'chickpea', 'kidneybeans', 'pigeonpeas', 'mothbeans',
  'mungbean', 'blackgram', 'lentil', 'pomegranate', 'banana', 'mango',
  'grapes', 'watermelon', 'muskmelon', 'apple', 'orange', 'papaya',
  'coconut', 'cotton', 'jute', 'coffee', 'wheat', 'sugarcane',
  'tomato', 'potato', 'onion', 'chilli', 'turmeric', 'garlic',
  'ginger', 'soybean', 'groundnut', 'sunflower', 'mustard', 'sesame',
  'barley', 'sorghum', 'pearlmillet', 'fingermillet', 'brinjal', 'cabbage',
  'cauliflower', 'carrot', 'pineapple', 'guava', 'tea', 'tobacco',
  'cashew', 'cardamom'
];

const CATEGORIES = ['All', 'Cereal', 'Pulse', 'Fruit', 'Cash Crop', 'Vegetable', 'Spice', 'Oilseed'];

const SOIL_PRESETS = ['rice', 'chickpea', 'cotton', 'banana'];

const QUICK_LOCATIONS = ['Telangana', 'Punjab', 'Maharashtra', 'Bihar', 'Haryana', 'Assam'];

const VIEWPORTS = [
  { name: 'Desktop Full HD', width: 1920, height: 1080 },
  { name: 'Desktop Standard', width: 1366, height: 768 },
  { name: 'Laptop Compact', width: 1280, height: 800 },
  { name: 'Tablet Landscape', width: 1024, height: 768 },
  { name: 'Tablet Portrait', width: 768, height: 1024 },
  { name: 'Mobile iPhone 14', width: 390, height: 844 },
  { name: 'Mobile Standard', width: 375, height: 812 },
  { name: 'Mobile Android Compact', width: 360, height: 740 },
  { name: 'Mobile Large', width: 414, height: 896 },
  { name: 'Large Monitor', width: 1600, height: 900 }
];

const BOUNDARY_SOIL_INPUTS = [
  { id: 'n_val', valid: [0, 50, 140, 300], invalid: [-1, 301] },
  { id: 'p_val', valid: [0, 48, 120, 250], invalid: [-5, 251] },
  { id: 'k_val', valid: [0, 40, 200, 300], invalid: [-1, 305] },
  { id: 'ph_val', valid: [3.5, 6.4, 7.2, 9.9], invalid: [3.4, 10.0] },
  { id: 'temp_val', valid: [-10, 24.5, 38, 55], invalid: [-11, 56] },
  { id: 'humidity_val', valid: [10, 75, 95, 100], invalid: [9, 101] },
  { id: 'rainfall_val', valid: [0, 240, 1200, 2500], invalid: [-1, 2501] }
];

module.exports = {
  CROPS_CATALOG_SAMPLE,
  CATEGORIES,
  SOIL_PRESETS,
  QUICK_LOCATIONS,
  VIEWPORTS,
  BOUNDARY_SOIL_INPUTS
};
