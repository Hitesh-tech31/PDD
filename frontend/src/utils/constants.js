export const DEVICE_TYPES = [
  { value: 'power_bank', label: 'Power Bank' },
  { value: 'wall_adapter', label: 'Wall Adapter + Cable' },
  { value: 'laptop_charger', label: 'Laptop Charger' },
  { value: 'wireless_magsafe', label: 'Wireless / MagSafe' },
  { value: 'venue_station', label: 'Venue Charging Station' },
];

export const CONNECTOR_TYPES = [
  { value: 'usb_c', label: 'USB-C' },
  { value: 'lightning', label: 'Lightning' },
  { value: 'micro_usb', label: 'Micro-USB' },
  { value: 'usb_a', label: 'USB-A' },
  { value: 'wireless_qi', label: 'Wireless Qi / MagSafe' },
  { value: 'laptop_usb_c_pd', label: 'Laptop USB-C PD' },
];

export const WATTAGE_TIERS = [
  { value: '', label: 'Any wattage', min: undefined, max: undefined },
  { value: 'standard', label: 'Standard (< 18W)', min: 5, max: 17 },
  { value: 'fast', label: 'Fast (18W–30W)', min: 18, max: 30 },
  { value: 'high', label: 'High Power (45W–65W+)', min: 45, max: undefined },
  { value: 'laptop', label: '100W Laptop PD', min: 100, max: undefined },
];

export const RADIUS_OPTIONS = [
  { value: 0.5, label: '500 m' },
  { value: 1, label: '1 km' },
  { value: 3, label: '3 km' },
  { value: 5, label: '5 km' },
  { value: 10, label: '10 km' },
  { value: 25, label: '25 km' },
  { value: 50, label: '50 km' },
  { value: 'all', label: 'Show All' },
];

export const SHARING_TYPES = [
  { value: 'free', label: 'Free Community Share' },
  { value: 'deposit', label: 'Refundable Deposit' },
  { value: 'paid', label: 'Small Hourly Fee' },
];

export const VENUE_TYPES = [
  { value: 'individual', label: 'Individual / Student' },
  { value: 'cafe', label: 'Cafe' },
  { value: 'library', label: 'Library' },
  { value: 'shop', label: 'Local Shop' },
  { value: 'campus', label: 'Campus Hub' },
];

export const REVIEW_TAGS = [
  'Fast Charging',
  'Punctual',
  'Friendly',
  'Safe Location',
  'Accurate Listing',
];

export const DURATION_OPTIONS = [
  { value: 30, label: '30 minutes' },
  { value: 60, label: '1 hour' },
  { value: 120, label: '2 hours' },
  { value: 180, label: '3 hours' },
  { value: 240, label: '4 hours' },
];

export const DEFAULT_MAP_CENTER = { lat: 12.9716, lng: 77.5946 }; // Bengaluru fallback when geolocation unavailable

export function labelFor(list, value) {
  return list.find((item) => item.value === value)?.label || value;
}
