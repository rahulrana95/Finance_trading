import { definePreset } from '@primeuix/themes';
import Aura from '@primeuix/themes/aura';

/** Aura, tuned to the Koshava mocks: ink-black primary, warm neutral surfaces. */
export const KoshavaPreset = definePreset(Aura, {
  semantic: {
    primary: {
      50: '{zinc.50}',
      100: '{zinc.100}',
      200: '{zinc.200}',
      300: '{zinc.300}',
      400: '{zinc.400}',
      500: '{zinc.500}',
      600: '{zinc.600}',
      700: '{zinc.700}',
      800: '{zinc.800}',
      900: '{zinc.900}',
      950: '{zinc.950}',
    },
    colorScheme: {
      light: {
        primary: { color: '#16181D', contrastColor: '#ffffff', hoverColor: '#2A2E36', activeColor: '#000000' },
      },
      dark: {
        primary: { color: '#ECEDEF', contrastColor: '#0F1115', hoverColor: '#ffffff', activeColor: '#C4C7CE' },
      },
    },
  },
});
