import React, { useEffect, useState } from 'react';
import { Text, TextInput, View } from 'react-native';
import Animated from 'react-native-reanimated';

import { Button } from '@/components/common/Button';
import { FuriganaText } from '@/components/common/FuriganaText';
import { Icon } from '@/components/common/Icon';
import { getSemanticColors } from '@/constants/semantic-colors';
import { evaluatePassageAnswer } from '@/core/answer/evaluatePassageAnswer';
import { isAcceptedAnswer } from '@/core/level/testAnswer';
import type { PassageQuestion as PassageQuestionType } from '@/data/curriculum/passageRepository';
import { useDatabase } from '@/data/hooks/useDatabase';
import { useFuriganaPreference } from '@/data/hooks/useFuriganaPreference';
import { useHaptics } from '@/data/hooks/useHaptics';
import { recordTestAnswer } from '@/data/level/levelGate';
import { usePaintedColorScheme } from '@/hooks/use-painted-color-scheme';
import { useFeedbackMotion } from '@/hooks/useFeedbackMotion';
import {
  upsertPassagePracticeResult,
  type PassagePracticeResult,
} from '@/data/user/passagePracticeRepository';
import { cn } from '@/utils/cn';

type PassageQuestionProps = {
  passageId: string;
  question: PassageQuestionType;
  /** 1-based position, for the card's "COMPREHENSION · 1 OF 2" kicker. */
  position: number;
  total: number;
  savedResult: PassagePracticeResult | null;
  onAnswerSubmitted: (result: PassagePracticeResult) => void;
  /**
   * Level test (spec §7.4): tolerant matching; a wrong answer shows only "Not correct. Try
   * again." and is never stored or revealed; only a correct answer is stored.
   */
  testMode?: boolean;
};

const TEST_WRONG_ANSWER = 'Not correct. Try again.';

/** In test mode only a correct saved row counts; an old practice miss starts fresh. */
function initialResult(
  savedResult: PassagePracticeResult | null,
  testMode: boolean,
): 'correct' | 'incorrect' | null {
  if (!savedResult) return null;
  if (savedResult.isCorrect) return 'correct';
  return testMode ? null : 'incorrect';
}

function formatAcceptedAnswers(acceptedAnswers: string[]): string {
  return acceptedAnswers.filter((answer) => answer.trim().length > 0).join(' / ');
}

export function PassageQuestion({
  passageId,
  question,
  position,
  total,
  savedResult,
  onAnswerSubmitted,
  testMode = false,
}: PassageQuestionProps) {
  const { userDb } = useDatabase();
  const { mode: furiganaMode, knownKanji } = useFuriganaPreference();
  const colors = getSemanticColors(usePaintedColorScheme());
  const { play: playHaptic } = useHaptics();
  const [userAnswer, setUserAnswer] = useState(
    initialResult(savedResult, testMode) ? (savedResult?.userAnswer ?? '') : '',
  );
  const [focused, setFocused] = useState(false);
  const [result, setResult] = useState<'correct' | 'incorrect' | null>(
    initialResult(savedResult, testMode),
  );
  // Counts submits so a second wrong try plays the motion again. A saved
  // result shown on open stays still (0 = nothing submitted here).
  const [attempt, setAttempt] = useState(0);
  const motionStyle = useFeedbackMotion(
    result === 'correct' ? 'pop' : result === 'incorrect' ? 'thud' : null,
    attempt,
  );

  useEffect(() => {
    const saved = initialResult(savedResult, testMode);
    setUserAnswer(saved ? (savedResult?.userAnswer ?? '') : '');
    setResult(saved);
    setAttempt(0);
  }, [savedResult, question.id, testMode]);

  const trimmedAnswer = userAnswer.trim();
  const isCorrect = result === 'correct';
  // BUG5: only a correct answer closes the question. An incorrect one stays
  // editable so the learner can retry; the upsert overwrites on the
  // (passage_id, question_id) primary key either way.
  const canSubmit = trimmedAnswer.length > 0 && !isCorrect;

  const handleSubmit = () => {
    if (!canSubmit) {
      return;
    }

    const evaluation = testMode
      ? isAcceptedAnswer(userAnswer, question.acceptedAnswers)
        ? 'correct'
        : 'incorrect'
      : evaluatePassageAnswer(userAnswer, question.acceptedAnswers);
    setResult(evaluation);
    setAttempt((value) => value + 1);
    playHaptic(evaluation === 'correct' ? 'light' : 'error');

    const practiceResult: PassagePracticeResult = {
      passageId,
      questionId: question.id,
      isCorrect: evaluation === 'correct',
      userAnswer: userAnswer.trim(),
      answeredAt: new Date().toISOString(),
    };

    if (testMode) {
      // A wrong answer is never stored. A failed write leaves the passage not passed; the level
      // test screen re-reads the stored rows, so it never claims a pass that was not saved.
      if (practiceResult.isCorrect) {
        recordTestAnswer(userDb, passageId, question.id, practiceResult.userAnswer, true);
      }
    } else {
      upsertPassagePracticeResult(userDb, practiceResult);
    }
    onAnswerSubmitted(practiceResult);
  };

  const acceptedAnswersLabel = formatAcceptedAnswers(question.acceptedAnswers);
  // Reveal accepted answers only after a correct submit so "Try again" is not
  // just copy-paste from the feedback line.
  // Test mode never shows an accepted answer, not even after a correct one.
  const feedbackMessage =
    result === 'correct'
      ? testMode
        ? 'Correct'
        : `Correct. Accepted answer: ${acceptedAnswersLabel}`
      : result === 'incorrect'
        ? testMode
          ? TEST_WRONG_ANSWER
          : 'Incorrect'
        : null;
  const retryLabel = result === 'incorrect' && !testMode;

  // Field chrome follows the kit's answer-input states: jade while focused,
  // then the feedback hue once the answer has been graded.
  const fieldStateClass =
    result === 'correct'
      ? 'border-feedback-correct bg-feedback-correct-soft'
      : result === 'incorrect'
        ? 'border-feedback-incorrect bg-feedback-incorrect-soft'
        : focused
          ? 'border-brand-500 bg-surface-elevated'
          : 'border-border bg-surface-elevated';

  return (
    <View
      testID={`passage-question-${question.id}`}
      className="rounded-radius-lg border border-border bg-surface p-space-md shadow-e1">
      <Text className="text-overline font-ui-bold uppercase tracking-[0.12em] text-faint">
        {`Comprehension · ${position} of ${total}`}
      </Text>

      <FuriganaText
        text={question.promptFurigana ?? question.prompt}
        mode={furiganaMode}
        knownKanji={knownKanji}
        accessibilityRole="header"
        className="font-jp-medium text-primary"
        style={{ fontSize: 17, lineHeight: 30 }}
      />

      <Animated.View style={motionStyle}>
        <TextInput
          accessibilityLabel={`${question.prompt} Your answer.`}
          autoCapitalize="none"
          autoCorrect={false}
          editable={!isCorrect}
          onChangeText={setUserAnswer}
          onFocus={() => setFocused(true)}
          onBlur={() => setFocused(false)}
          placeholder="Your answer"
          placeholderTextColor={colors.faint}
          testID={`passage-question-input-${question.id}`}
          value={userAnswer}
          className={cn(
            'mt-space-sm min-h-[48px] rounded-radius-md border-[1.5px] px-space-md py-space-sm text-body font-jp-medium text-primary',
            fieldStateClass,
          )}
        />
      </Animated.View>

      {isCorrect ? null : (
        <Button
          label={retryLabel ? 'Try again' : 'Submit'}
          accessibilityLabel={retryLabel ? 'Try again' : 'Submit answer'}
          disabled={!canSubmit}
          onPress={handleSubmit}
          testID={`passage-question-submit-${question.id}`}
          className="mt-space-sm"
        />
      )}

      {result === null ? null : (
        <View
          accessibilityLiveRegion="polite"
          accessibilityLabel={feedbackMessage ?? undefined}
          testID={`passage-question-feedback-${question.id}`}
          className={cn(
            'mt-space-sm flex-row items-start gap-space-sm rounded-radius-md px-space-md py-space-sm',
            result === 'correct' ? 'bg-feedback-correct-soft' : 'bg-feedback-incorrect-soft',
          )}>
          <Icon
            name={result === 'correct' ? 'correct' : 'close'}
            size={16}
            strokeWidth={2.4}
            className={
              result === 'correct' ? 'text-feedback-correct-deep' : 'text-feedback-incorrect-deep'
            }
          />
          <View className="flex-1">
            <Text
              className={cn(
                'text-body-sm font-ui-bold',
                result === 'correct'
                  ? 'text-feedback-correct-deep'
                  : 'text-feedback-incorrect-deep',
              )}>
              {result === 'correct' ? 'Correct' : testMode ? TEST_WRONG_ANSWER : 'Incorrect'}
            </Text>
            {result === 'correct' && !testMode ? (
              <Text className="mt-space-xs text-body-sm font-ui-medium text-feedback-correct-deep">
                Accepted answer: {acceptedAnswersLabel}
              </Text>
            ) : null}
          </View>
        </View>
      )}
    </View>
  );
}
