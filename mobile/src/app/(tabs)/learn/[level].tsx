import { Redirect, useLocalSearchParams, type Href } from 'expo-router';
import React from 'react';

/**
 * Rollout redirect: a level is a Browse *filter*, never a navigational
 * container (UX-DR13). The old `/learn/[level]` route forwards into Browse with
 * that ladder level preselected. An old JLPT link (`/learn/N5`) has no level
 * number and opens Browse unfiltered.
 */
export default function LearnLevelRedirect() {
  const params = useLocalSearchParams<{ level: string; type?: string }>();
  const parsed = Number(params.level);
  const level = Number.isInteger(parsed) && parsed >= 1 ? parsed : null;

  if (level === null) {
    return <Redirect href="/browse" />;
  }

  const typeParam = params.type ? `&type=${params.type}` : '';
  return <Redirect href={`/browse?level=${level}${typeParam}` as Href} />;
}
