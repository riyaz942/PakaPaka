import { router, useFocusEffect, useLocalSearchParams } from 'expo-router';
import React, { useCallback, useState } from 'react';
import { KeyboardAvoidingView, Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Icon } from '@/components/common/Icon';
import { ScreenHeader } from '@/components/common/ScreenHeader';
import { PassageReader } from '@/components/read/PassageReader';
import { MaxContentWidth } from '@/constants/theme';
import { isLevelTestPassed, LEVEL_TEST_PASSAGES } from '@/core/level/levelState';
import {
  getPassageById,
  getPassageQuestions,
  listPassagesByLevel,
  type PassageDetail,
  type PassageListItem,
  type PassageQuestion,
} from '@/data/curriculum/passageRepository';
import { getPassageWordSpans, type PassageWordSpan } from '@/data/curriculum/passageSpans';
import { useDatabase } from '@/data/hooks/useDatabase';
import {
  getLevelTestProgress,
  refreshLevelProgress,
  type LevelTestProgress,
} from '@/data/level/levelGate';
import {
  getPassagePracticeResults,
  type PassagePracticeResult,
} from '@/data/user/passagePracticeRepository';
import { cn } from '@/utils/cn';

type OpenPassage = {
  passage: PassageDetail;
  questions: PassageQuestion[];
  wordSpans: PassageWordSpan[];
};

function parseLevel(value: string | undefined): number | null {
  const level = Number(value);
  return Number.isInteger(level) && level >= 1 ? level : null;
}

/**
 * The level test (spec §7.4, §7.8): pass 2 of the level's passages. Built from the passage
 * reader with its questions in test mode. Opens from the Home level test card.
 */
export default function LevelTestScreen() {
  const params = useLocalSearchParams<{ level: string }>();
  const level = parseLevel(params.level);
  const { curriculumDb, userDb } = useDatabase();
  const [progress, setProgress] = useState<LevelTestProgress | null>(null);
  const [passages, setPassages] = useState<PassageListItem[]>([]);
  const [open, setOpen] = useState<OpenPassage | null>(null);
  // Only correct rows: a practice-mode miss is not part of the test.
  const [correctResults, setCorrectResults] = useState<PassagePracticeResult[]>([]);

  const readProgress = useCallback((): LevelTestProgress | null => {
    if (level === null) return null;
    const result = getLevelTestProgress(curriculumDb, userDb, level);
    const next = result.ok ? result.value : null;
    setProgress(next);
    return next;
  }, [curriculumDb, userDb, level]);

  useFocusEffect(
    useCallback(() => {
      if (level === null) return;
      try {
        setPassages(listPassagesByLevel(curriculumDb, level));
      } catch {
        setPassages([]);
      }
      readProgress();
    }, [curriculumDb, level, readProgress]),
  );

  const readCorrectResults = useCallback(
    (passageId: string) => {
      try {
        setCorrectResults(getPassagePracticeResults(userDb, passageId).filter((row) => row.isCorrect));
      } catch {
        setCorrectResults([]);
      }
    },
    [userDb],
  );

  const openPassage = useCallback(
    (passageId: string) => {
      try {
        const passage = getPassageById(curriculumDb, passageId);
        if (!passage) return;
        setOpen({
          passage,
          questions: getPassageQuestions(curriculumDb, passageId),
          wordSpans: getPassageWordSpans(curriculumDb, passageId),
        });
        readCorrectResults(passageId);
      } catch {
        setOpen(null);
      }
    },
    [curriculumDb, readCorrectResults],
  );

  const handleAnswerSubmitted = useCallback(
    (result: PassagePracticeResult) => {
      if (!result.isCorrect) return;
      readCorrectResults(result.passageId);
      const next = readProgress();
      if (next && isLevelTestPassed(next.passed)) {
        // The 2nd passed passage completes the level; Home shows the level-up card.
        refreshLevelProgress(curriculumDb, userDb);
        router.replace('/dashboard');
      }
    },
    [curriculumDb, userDb, readCorrectResults, readProgress],
  );

  const openState = open
    ? progress?.passages.find((entry) => entry.passageId === open.passage.id)
    : undefined;

  return (
    <KeyboardAvoidingView behavior="padding" className="flex-1 bg-background">
      <ScreenHeader
        title={level === null ? 'Level test' : `Level ${level} test`}
        backAccessibilityLabel={open ? 'Back to the test passages' : 'Back to Home'}
        backTestID="level-test-back"
        onBack={open ? () => setOpen(null) : undefined}
      />
      <SafeAreaView
        edges={['left', 'right']}
        className="flex-1 px-space-lg pt-space-md"
        style={{ alignSelf: 'center', maxWidth: MaxContentWidth, width: '100%' }}>
        <ScrollView contentContainerClassName="gap-space-md pb-space-xl" keyboardShouldPersistTaps="handled">
          {open ? (
            <>
              {openState?.passed ? (
                <View
                  testID="level-test-passed"
                  accessibilityLiveRegion="polite"
                  className="flex-row items-center gap-space-sm rounded-radius-md bg-feedback-correct-soft px-space-md py-space-sm">
                  <Icon name="correct" size={16} strokeWidth={2.4} className="text-feedback-correct-deep" />
                  <Text className="flex-1 text-body-sm font-ui-bold text-feedback-correct-deep">Passed</Text>
                  <Text className="text-body-sm font-ui-bold text-feedback-correct-deep">
                    {`${progress?.passed ?? 0} of ${LEVEL_TEST_PASSAGES}`}
                  </Text>
                </View>
              ) : null}
              <PassageReader
                passage={open.passage}
                questions={open.questions}
                practiceResults={correctResults}
                wordSpans={open.wordSpans}
                recentWord={null}
                onAnswerSubmitted={handleAnswerSubmitted}
                testMode
              />
            </>
          ) : (
            passages.map((passage) => {
              const state = progress?.passages.find((entry) => entry.passageId === passage.id);
              const passed = state?.passed ?? false;
              const closed = !passed && !(state?.canTake ?? false);
              return (
                <Pressable
                  key={passage.id}
                  accessibilityRole="button"
                  accessibilityLabel={
                    closed
                      ? `${passage.title}. Learn these words first`
                      : passed
                        ? `${passage.title}. Passed`
                        : `Open ${passage.title}`
                  }
                  accessibilityState={{ disabled: closed }}
                  disabled={closed}
                  onPress={() => openPassage(passage.id)}
                  testID={`level-test-passage-${passage.id}`}
                  className={cn(
                    'min-h-[44px] flex-row items-center gap-space-md rounded-radius-lg border border-border bg-surface p-space-md shadow-e1',
                    closed && 'opacity-60',
                  )}>
                  <View className="flex-1">
                    <Text className="text-body font-jp-bold text-primary">{passage.title}</Text>
                    {closed ? (
                      <Text className="mt-space-xs text-body-sm font-ui-semibold text-muted">
                        Learn these words first
                      </Text>
                    ) : passed ? (
                      <Text className="mt-space-xs text-body-sm font-ui-bold text-feedback-correct-deep">
                        Passed
                      </Text>
                    ) : null}
                  </View>
                  {closed ? null : (
                    <Icon name="chevron" size={18} strokeWidth={2.4} className="text-faint" />
                  )}
                </Pressable>
              );
            })
          )}
        </ScrollView>
      </SafeAreaView>
    </KeyboardAvoidingView>
  );
}
