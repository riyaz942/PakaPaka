import { useEffect, useState } from 'react';
import { Modal, Text, TextInput, View } from 'react-native';

import { Button } from '@/components/common/Button';
import { useSheetFrame } from '@/hooks/useWideLayout';
import { cn } from '@/utils/cn';

import { matchesClearPhrase } from './clearProgressPhrase';

type ClearProgressSheetProps = {
  visible: boolean;
  /** Signed in adds a line about the synced copy and the other devices. */
  signedIn: boolean;
  /** Disables the buttons while the erase (and the sync) runs. */
  busy: boolean;
  error: string | null;
  onConfirm: () => void;
  onCancel: () => void;
};

/**
 * Clearing progress cannot be undone. The learner types a phrase before the red
 * button turns on. The typed text stays in local state and is never logged.
 */
export function ClearProgressSheet({
  visible,
  signedIn,
  busy,
  error,
  onConfirm,
  onCancel,
}: ClearProgressSheetProps) {
  const sheetFrame = useSheetFrame();
  const [text, setText] = useState('');

  useEffect(() => {
    if (!visible) setText('');
  }, [visible]);

  return (
    <Modal
      visible={visible}
      animationType="slide"
      transparent
      statusBarTranslucent
      onRequestClose={() => {
        // A close while the erase runs would leave it running behind a closed sheet.
        if (!busy) onCancel();
      }}>
      <View className="flex-1 justify-end bg-black/50">
        <View
          className={cn(
            'gap-space-md rounded-t-radius-xl border-t border-border bg-surface px-space-lg pb-space-2xl pt-space-lg shadow-e3',
            sheetFrame.className,
          )}
          style={sheetFrame.style}
          testID="clear-progress-sheet">
          <View className="h-1 w-10 self-center rounded-radius-full bg-border" />
          <Text className="text-title-lg font-ui-extrabold text-primary">Clear progress?</Text>
          <Text className="text-body text-secondary">
            This erases all your progress on this device. You cannot undo it. Back up first if you
            want to keep it.
          </Text>
          {signedIn ? (
            <Text className="text-body text-secondary">
              Your synced copy will be erased too, and your other devices will be cleared the next
              time they sync. If you are offline now, your synced copy is erased the next time this
              device syncs.
            </Text>
          ) : null}
          <TextInput
            accessibilityLabel="Type clear my progress to confirm"
            autoCapitalize="none"
            autoCorrect={false}
            className="min-h-[48px] rounded-radius-sm border border-border bg-surface px-space-md text-body font-ui text-primary"
            editable={!busy}
            onChangeText={setText}
            placeholder="clear my progress"
            testID="clear-progress-input"
            value={text}
          />
          {error ? (
            <Text className="text-caption font-ui-medium text-feedback-incorrect-deep">{error}</Text>
          ) : null}
          <View className="gap-space-sm pt-space-sm">
            <Button
              label={busy ? 'Clearing…' : 'Clear progress'}
              onPress={onConfirm}
              variant="destructive"
              disabled={busy || !matchesClearPhrase(text)}
              testID="clear-progress-confirm"
            />
            <Button
              label="Cancel"
              onPress={onCancel}
              variant="ghost"
              disabled={busy}
              testID="clear-progress-cancel"
            />
          </View>
        </View>
      </View>
    </Modal>
  );
}
