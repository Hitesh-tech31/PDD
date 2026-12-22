export const DEVICE_TYPES = [
  { value: 'power_bank', label: 'Power Bank' },
  { value: 'wall_adapter', label: 'Wall Adapter' },
  { value: 'laptop_charger', label: 'Laptop Charger' },
  { value: 'wireless_magsafe', label: 'Wireless / MagSafe' },
  { value: 'venue_station', label: 'Venue Station' },
];

export const CONNECTOR_TYPES = [
  { value: 'usb_c', label: 'USB-C' },
  { value: 'lightning', label: 'Lightning' },
  { value: 'micro_usb', label: 'Micro-USB' },
  { value: 'usb_a', label: 'USB-A' },
  { value: 'wireless_qi', label: 'Wireless Qi' },
  { value: 'laptop_usb_c_pd', label: 'Laptop PD' },
];

export const WATTAGE_TIERS = [
  { value: '', label: 'Any W', min: undefined, max: undefined },
  { value: 'standard', label: '<18W', min: 5, max: 17 },
  { value: 'fast', label: '18–30W', min: 18, max: 30 },
  { value: 'high', label: '45W+', min: 45, max: undefined },
  { value: 'laptop', label: '100W+', min: 100, max: undefined },
];

export const RADIUS_OPTIONS = [
  { value: 1, label: '1 km' },
  { value: 3, label: '3 km' },
  { value: 5, label: '5 km' },
  { value: 10, label: '10 km' },
  { value: 25, label: '25 km' },
  { value: 50, label: '50 km' },
  { value: 'all', label: 'Show All' },
];

export const SHARING_TYPES = [
  { value: 'free', label: 'Free Share' },
  { value: 'deposit', label: 'Deposit' },
  { value: 'paid', label: 'Hourly Fee' },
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
  { value: 30, label: '30 min' },
  { value: 60, label: '1 hour' },
  { value: 120, label: '2 hours' },
  { value: 180, label: '3 hours' },
  { value: 240, label: '4 hours' },
];

export const DEFAULT_MAP_CENTER = { lat: 12.9716, lng: 77.5946 };

export function labelFor(list, value) {
  return list.find((item) => item.value === value)?.label || value;
}
