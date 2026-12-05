import { setWasmUrl } from '@lottiefiles/dotlottie-react';
import { Asset } from 'expo-asset';

// Serve the Lottie renderer's wasm from this origin. Its default CDN URL fails
// offline and the CSP (connect-src 'self') blocks it in production.
// eslint-disable-next-line @typescript-eslint/no-require-imports -- Metro asset require; the rule's allow-list lacks .wasm
setWasmUrl(Asset.fromModule(require('@lottiefiles/dotlottie-web/dist/dotlottie-player.wasm')).uri);
