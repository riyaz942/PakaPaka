import '@/global.css';
import '@/platform/registerWebAnimatedClassNames';

import { DarkTheme, DefaultTheme, ThemeProvider } from '@react-navigation/native';
import { useFonts } from 'expo-font';
import { Stack } from 'expo-router';
import * as SplashScreen from 'expo-splash-screen';
import { StatusBar } from 'expo-status-bar';
import React, { useEffect } from 'react';
import { View } from 'react-native';
import { SafeAreaProvider, useSafeAreaInsets } from 'react-native-safe-area-context';

import { AnimatedSplashOverlay } from '@/components/animated-icon';
import { Banner } from '@/components/common/Banner';
import { SessionEndedHost } from '@/components/sync/SessionEndedHost';
import { SyncConflictDialog } from '@/components/sync/SyncConflictDialog';
import { BrowseOnlyBanner } from '@/components/tabs/BrowseOnlyBanner';
import { browseOnlyRootScreenLayout } from '@/components/tabs/BrowseOnlyScreenLayout';
import { appFonts } from '@/constants/fonts';
import { MaxAppWidth } from '@/constants/theme';
import { browseOnlySession } from '@/data/account/browseOnlySession';
import { useThemeMode } from '@/data/hooks/useThemeMode';
import { usePaintedColorScheme } from '@/hooks/use-painted-color-scheme';
import { usePortraitOrientationLock } from '@/hooks/usePortraitOrientationLock';
import { readUpdatesRuntimeMetadata } from '@/lib/safe-updates-metadata';
import { AccountProvider } from '@/providers/AccountProvider';
import { DatabaseProvider } from '@/providers/DatabaseProvider';
import { OnboardingRedirect } from '@/providers/OnboardingRedirect';
import { SyncProvider } from '@/providers/SyncProvider';
import { useCurriculumUpdateBanner } from '@/providers/CurriculumUpdateContext';
import { useTabMode } from '@/providers/TabModeContext';

function CurriculumUpdateBannerHost() {
  const insets = useSafeAreaInsets();
  const { showCurriculumUpdatedBanner, dismissCurriculumUpdatedBanner } =
    useCurriculumUpdateBanner();

  if (!showCurriculumUpdatedBanner) {
    return null;
  }

  // The banner itself is the inline v2 slot, so this host owns the placement:
  // floated under the status bar rather than a full-bleed bar.
  return (
    <View
      className="absolute left-0 right-0 top-0 z-10 px-space-md"
      style={{ paddingTop: insets.top + 12 }}
      pointerEvents="box-none">
      <Banner
        message="Curriculum updated"
        variant="success"
        visible
        autoDismissMs={3000}
        onDismiss={dismissCurriculumUpdatedBanner}
      />
    </View>
  );
}

/** Re-applies the stored light/dark preference on launch; Settings writes it. */
function ThemeModeHost() {
  useThemeMode();
  return null;
}

/**
 * Everything inside the databases. In a web browse-only tab (a second tab on a
 * copy of the owner tab's databases) the account is inert (no sync, sign-out
 * or erase), a banner says so, onboarding does not redirect, and screens that
 * study or write show the "Browse only" screen instead (BrowseOnlyScreenLayout).
 */
function AppShell() {
  const { browseOnly } = useTabMode();

  return (
    <AccountProvider session={browseOnly ? browseOnlySession : undefined}>
      <SyncProvider>
        <ThemeModeHost />
        <CurriculumUpdateBannerHost />
        <AnimatedSplashOverlay />
        <SyncConflictDialog />
        <BrowseOnlyBanner />
        {/* A desktop browser window can be any width; the app stays in a
            centered frame. Phones are always narrower than the cap. */}
        <View className="w-full flex-1 self-center" style={{ maxWidth: MaxAppWidth }}>
          <Stack screenLayout={browseOnlyRootScreenLayout}>
            <Stack.Screen name="index" options={{ headerShown: false }} />
            <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
            <Stack.Screen name="start" options={{ headerShown: false }} />
            <Stack.Screen name="onboarding" options={{ headerShown: false }} />
            <Stack.Screen
              name="review"
              options={{ headerShown: false, presentation: 'fullScreenModal' }}
            />
            <Stack.Screen
              name="lesson"
              options={{ headerShown: false, presentation: 'fullScreenModal' }}
            />
            <Stack.Screen name="levels" options={{ headerShown: false }} />
            <Stack.Screen name="level-test/[level]" options={{ headerShown: false }} />
            <Stack.Screen name="item/[id]" options={{ headerShown: false }} />
            <Stack.Screen name="passage/[id]" options={{ headerShown: false }} />
            <Stack.Screen name="compare" options={{ headerShown: false }} />
          </Stack>
        </View>
        {browseOnly ? null : <OnboardingRedirect />}
        <SessionEndedHost />
      </SyncProvider>
    </AccountProvider>
  );
}

function RootLayoutContent() {
  const isDark = usePaintedColorScheme() === 'dark';

  return (
    <View className="flex-1 bg-background">
      <StatusBar style={isDark ? 'light' : 'dark'} />
      <ThemeProvider value={isDark ? DarkTheme : DefaultTheme}>
        <DatabaseProvider>
          <AppShell />
        </DatabaseProvider>
      </ThemeProvider>
    </View>
  );
}

// Holds the native splash so the first frame is never drawn in a system font.
SplashScreen.preventAutoHideAsync();

export default function RootLayout() {
  usePortraitOrientationLock();
  const [fontsLoaded, fontError] = useFonts(appFonts);

  useEffect(() => {
    readUpdatesRuntimeMetadata();
  }, []);

  useEffect(() => {
    if (fontsLoaded) {
      SplashScreen.hideAsync();
    }
  }, [fontsLoaded]);

  // Faces are bundled, so a load failure means a broken build, not a slow
  // network — surface it instead of quietly rendering system fonts.
  if (fontError) {
    throw fontError;
  }

  if (!fontsLoaded) {
    return null;
  }

  return (
    <SafeAreaProvider>
      <RootLayoutContent />
    </SafeAreaProvider>
  );
}
