# Repository Guidelines

## Project Structure

- `mobile/src/` contains the PakaPaka Expo app. Put routes in `app/`, shared UI in `components/`, learning logic in `core/`, and SQLite access in `data/`. Bundled images and the seed database live in `mobile/assets/`.
- `curriculum/` holds the source JSON. The TypeScript tools in `scripts/` validate it and compile it into SQLite.
- `backend/src/` contains the Cloudflare Worker for authentication, sync, and web hosting. `web/` contains Curriculum Studio, the local content editor. `website/` holds the static landing page.

## Build and Run Locally

After cloning, run `git lfs install && git lfs pull` to fetch the curriculum database. Run `npm ci` in each package you use. Studio needs dependencies in both the repository root and `web/`.

| Directory | Command | Purpose |
| --- | --- | --- |
| Root | `npm run validate-schema && npm run compile-curriculum` | Validate curriculum edits and rebuild the database. |
| Root | `npm run studio` | Start the curriculum editor. |
| `mobile/` | `npm run ios` or `npm run android` | Build and launch the native development app. |
| `mobile/` | `npm start` | Start Expo for an installed development build. |
| `backend/` | `npm run dev` | Run the Worker locally with Wrangler. |

## Coding Style and Data Conventions

Use two-space indentation in TypeScript, PascalCase for components, and camelCase for functions. Prefix React hooks with `use`, as in `useReviewQueue`. Style mobile UI with semantic NativeWind tokens such as `text-primary`. Return `Result<T, AppError>` from fallible app operations.

Treat `curriculum.db` as read-only in the app. Store learner progress in `user.db` and add numbered schema migrations under `mobile/src/data/migrations/`.

## Testing Guidelines

In `mobile/`, run `npm run lint && npm run typecheck && npm test` for Expo ESLint, TypeScript, and Jest. Colocate `*.test.ts` or `*.test.tsx` with the code they exercise. Cross-cutting app tests live in `mobile/__tests__/`.

Run `npm test` at the root for curriculum tooling and `npm run test:studio` for the Studio server. In `backend/`, run `npm run typecheck && npm test` for TypeScript and Vitest. CI has no minimum coverage percentage.

## Commits and Pull Requests

Use a scoped, imperative subject, following the history’s `feat(browse): …` and `fix(nav): …` patterns. Open an issue before large changes. In the PR, describe the behavior change, link the relevant issue, and list the checks you ran.
