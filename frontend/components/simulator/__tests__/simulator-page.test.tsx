import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';

import SimulatorPage from '../../../pages/simulator';

describe('SimulatorPage', () => {
  it('shows Prediction Failed toast when backend is unreachable', async () => {
    Object.defineProperty(global, 'fetch', {
      configurable: true,
      value: jest.fn().mockRejectedValue(new Error('unreachable')),
    });

    render(<SimulatorPage />);

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Prediction Failed');
    });
  });
});
