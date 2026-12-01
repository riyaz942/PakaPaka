import { render, screen } from '@testing-library/react-native';
import React from 'react';

import { ItemDetailHeaderBar } from '@/components/learn/ItemDetailHeaderBar';
import type { ItemHeaderMeta } from '@/data/hooks/useItemHeaderMeta';

let mockMeta: ItemHeaderMeta = { itemType: null, level: null, srsStage: null, jlptLabel: null };

jest.mock('@/data/hooks/useItemHeaderMeta', () => ({
  useItemHeaderMeta: () => mockMeta,
}));

describe('ItemDetailHeaderBar', () => {
  it('names the type, the level and the SRS stage', () => {
    mockMeta = { itemType: 'kanji', level: 7, srsStage: 'guru', jlptLabel: 'N5 range' };
    render(<ItemDetailHeaderBar itemId="10" />);

    expect(screen.getByText('Kanji')).toBeTruthy();
    expect(screen.getByText('Level 7 · N5 range')).toBeTruthy();
    expect(screen.getByLabelText('Level 7, N5 range')).toBeTruthy();
    expect(screen.getByText('Guru')).toBeTruthy();
    expect(screen.getByLabelText('SRS stage: Guru')).toBeTruthy();
  });

  it('shows Beyond N4 for a later level', () => {
    mockMeta = { itemType: 'vocabulary', level: 30, srsStage: null, jlptLabel: 'Beyond N4' };
    render(<ItemDetailHeaderBar itemId="10" />);

    expect(screen.getByText('Level 30 · Beyond N4')).toBeTruthy();
  });

  it('drops the stage pill for an item that has never been taught', () => {
    mockMeta = { itemType: 'radical', level: 1, srsStage: null, jlptLabel: null };
    render(<ItemDetailHeaderBar itemId="10" />);

    expect(screen.getByText('Radical')).toBeTruthy();
    expect(screen.queryByTestId('item-detail-stage-pill')).toBeNull();
  });

  it('renders nothing until the item resolves', () => {
    mockMeta = { itemType: null, level: null, srsStage: null, jlptLabel: null };
    render(<ItemDetailHeaderBar itemId={null} />);

    expect(screen.queryByTestId('item-detail-type-badge')).toBeNull();
    expect(screen.queryByTestId('item-detail-level-badge')).toBeNull();
    expect(screen.queryByTestId('item-detail-stage-pill')).toBeNull();
  });
});
