import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { LandingPage } from '../pages/landing/LandingPage';
import { ChargerCard } from '../components/chargers/ChargerCard';
import { ToastProvider } from '../context/ToastContext';
import { AuthProvider } from '../context/AuthContext';

vi.mock('../services/authService', () => ({
  authService: {
    me: vi.fn().mockResolvedValue(null),
    login: vi.fn(),
    register: vi.fn(),
    logout: vi.fn(),
  },
}));

function renderWithProviders(ui) {
  return render(
    <MemoryRouter>
      <ToastProvider>
        <AuthProvider>{ui}</AuthProvider>
      </ToastProvider>
    </MemoryRouter>
  );
}

describe('RechargeMe Frontend Smoke Tests', () => {
  it('renders the landing page hero and workflow sections', () => {
    renderWithProviders(<LandingPage />);
    expect(screen.getByText(/Find nearby chargers & power banks/i)).toBeInTheDocument();
    expect(screen.getByText(/Handover PIN Verification/i)).toBeInTheDocument();
    expect(screen.getByText(/Verify PIN & Charge/i)).toBeInTheDocument();
  });

  it('renders ChargerCard with approximate location privacy badge', () => {
    const sampleCharger = {
      id: 'c1',
      title: 'Anker 65W Power Bank',
      device_type: 'power_bank',
      connector_types: ['usb_c', 'lightning'],
      wattage: 65,
      capacity_mah: 20000,
      cable_included: true,
      sharing_type: 'free',
      price_amount: 0,
      status: 'available',
      available_hours: '09:00 - 20:00',
      area_label: 'Central Library',
      location: { lat: 12.97, lng: 77.59, is_exact: false },
      distance_km: 0.4,
      walking_eta_minutes: 6,
      owner: { id: 'u1', name: 'Volt Cafe', trust_score: 4.8, total_reviews: 12 },
    };
    const onRequest = vi.fn();
    render(<ChargerCard charger={sampleCharger} onRequest={onRequest} />);
    expect(screen.getByText('Anker 65W Power Bank')).toBeInTheDocument();
    expect(screen.getByText(/approx\. location/i)).toBeInTheDocument();
    expect(screen.getByText('Free Share')).toBeInTheDocument();
    expect(screen.getByText('65W')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Request/i })).toBeEnabled();
  });
});
