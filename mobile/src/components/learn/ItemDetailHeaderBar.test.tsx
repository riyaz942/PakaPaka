import { render, screen } from '@testing-library/react-native';
import React from 'react';

import { ItemDetailHeaderBar } from '@/components/learn/ItemDetailHeaderBar';
import type { ItemHeaderMeta } from '@/data/hooks/useItemHeaderMeta';

let mockMeta: ItemHeaderMeta = { itemType: null, level: null, srsStage: null };

jest.mock('@/data/hooks/useItemHeaderMeta', () => ({
  useItemHeaderMeta: () => mockMeta,
}));

describe('ItemDetailHeaderBar', () => {
  it('names the type, the level and the SRS stage', () => {
    mockMeta = { itemType: 'kanji', level: 7, srsStage: 'guru' };
    render(<ItemDetailHeaderBar itemId="10" />);

    expect(screen.getByText('KANJI')).toBeTruthy();
    expect(screen.getByText('Level 7')).toBeTruthy();
    expect(screen.getByLabelText('Level 7')).toBeTruthy();
    expect(screen.queryByText(/N[1-5]/)).toBeNull();
    expect(screen.getByText('Guru')).toBeTruthy();
    expect(screen.getByLabelText('SRS stage: Guru')).toBeTruthy();
  });

  it('drops the stage pill for an item that has never been taught', () => {
    mockMeta = { itemType: 'radical', level: 1, srsStage: null };
    render(<ItemDetailHeaderBar itemId="10" />);

    expect(screen.getByText('RADICAL')).toBeTruthy();
    expect(screen.queryByTestId('item-detail-stage-pill')).toBeNull();
  });

  it('renders nothing until the item resolves', () => {
    mockMeta = { itemType: null, level: null, srsStage: null };
    render(<ItemDetailHeaderBar itemId={null} />);

    expect(screen.queryByTestId('item-detail-type-badge')).toBeNull();
    expect(screen.queryByTestId('item-detail-level-badge')).toBeNull();
    expect(screen.queryByTestId('item-detail-stage-pill')).toBeNull();
  });
});
