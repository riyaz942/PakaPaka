import { isAcceptedAnswer } from '@/core/level/testAnswer';

// The widened accepted answers of a passage question (spec §7.6): kanji and kana forms.
const ACCEPTED = ['学校', 'がっこう'];

describe('isAcceptedAnswer', () => {
  it.each(['がっこう', '学校', '学校です', '学校。'])('accepts %s', (answer) => {
    expect(isAcceptedAnswer(answer, ACCEPTED)).toBe(true);
  });

  it('accepts an answer without です when the accepted form has it', () => {
    expect(isAcceptedAnswer('学校', ['学校です'])).toBe(true);
  });

  it('ignores punctuation and spaces anywhere', () => {
    expect(isAcceptedAnswer(' 学校、です！ ', ACCEPTED)).toBe(true);
    expect(isAcceptedAnswer('がっこう?', ACCEPTED)).toBe(true);
  });

  it('accepts the katakana form of a kana answer', () => {
    expect(isAcceptedAnswer('ガッコウ', ACCEPTED)).toBe(true);
  });

  it('rejects a different word', () => {
    expect(isAcceptedAnswer('図書館', ACCEPTED)).toBe(false);
  });

  it('rejects an empty answer, punctuation only, or です alone', () => {
    expect(isAcceptedAnswer('', ACCEPTED)).toBe(false);
    expect(isAcceptedAnswer('。', ACCEPTED)).toBe(false);
    expect(isAcceptedAnswer('です', ACCEPTED)).toBe(false);
  });

  it('does not match an empty accepted entry', () => {
    expect(isAcceptedAnswer('です', ['', 'です'])).toBe(false);
  });
});
