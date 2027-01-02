/**
 * @module main
 * @description Groovebox Vue application entry point.
 * Import order: USX tokens → layout/elements → themes → usx-standard → usx-prose → PicoCSS → Groovebox extensions
 */
import { createApp } from 'vue';
import { createPinia } from 'pinia';
import App from './App.vue';
import { router } from './router';
import { useThemeStore } from './stores/theme';

import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/inter/700.css';
import '@fontsource/merriweather/400.css';
import '@fontsource/merriweather/700.css';
import '@fontsource/jetbrains-mono/400.css';
import '@fontsource/jetbrains-mono/600.css';

import './styles/tokens-color.css'
import './styles/tokens-typography.css'
import './styles/tokens-spacing.css'
import './styles/tokens-touch.css'
import './styles/tokens-layout.css'
import './styles/tokens-elements.css'
import './styles/tokens-components.css'
import './styles/dark.css'
import './styles/usx-standard.css'
import './styles/usx-prose.css'

import '@picocss/pico/css/pico.css';
import 'material-symbols/outlined.css';

import './styles/groovebox-extensions.css';

const app = createApp(App);
const pinia = createPinia();
app.use(pinia);
app.use(router);
useThemeStore(pinia).init();
app.mount('#app');
