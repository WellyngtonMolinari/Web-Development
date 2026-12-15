import { render, screen } from '@testing-library/react';
import Game from './App';

test('renders the game and the first player status', () => {
  render(<Game />);
  expect(screen.getByText(/next player: x/i)).toBeInTheDocument();
});
