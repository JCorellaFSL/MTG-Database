/**
 * Chakra UI Theme Configuration for MTG Master Suite
 * 
 * Custom theme with MTG-inspired colors and styling.
 */

import { extendTheme, type ThemeConfig } from '@chakra-ui/react';

// MTG Color Palette
const colors = {
  mtg: {
    white: '#FFFBD5',
    blue: '#0E68AB',
    black: '#150B00',
    red: '#D3202A',
    green: '#00733E',
    colorless: '#CAC5C0',
  },
  brand: {
    50: '#E6F2FF',
    100: '#BAD9FF',
    200: '#8DC1FF',
    300: '#61A8FF',
    400: '#3490FF',
    500: '#0E68AB',
    600: '#0B5389',
    700: '#083E67',
    800: '#052A45',
    900: '#021523',
  },
};

// Theme configuration
const config: ThemeConfig = {
  initialColorMode: 'dark',
  useSystemColorMode: false,
};

// Component style overrides
const components = {
  Button: {
    defaultProps: {
      colorScheme: 'brand',
    },
    variants: {
      solid: {
        bg: 'brand.500',
        color: 'white',
        _hover: {
          bg: 'brand.600',
        },
      },
      mtg: (props: any) => ({
        bg: colors.mtg[props.color as keyof typeof colors.mtg] || colors.mtg.colorless,
        color: props.color === 'white' ? 'gray.800' : 'white',
        _hover: {
          opacity: 0.8,
        },
      }),
    },
  },
  Card: {
    baseStyle: {
      container: {
        borderRadius: 'lg',
        overflow: 'hidden',
        transition: 'all 0.2s',
        _hover: {
          transform: 'translateY(-4px)',
          shadow: 'xl',
        },
      },
    },
  },
  Input: {
    defaultProps: {
      focusBorderColor: 'brand.500',
    },
  },
  Badge: {
    variants: {
      rarity: (props: any) => {
        const rarityColors: Record<string, any> = {
          common: { bg: 'gray.600', color: 'white' },
          uncommon: { bg: 'gray.400', color: 'gray.800' },
          rare: { bg: 'yellow.500', color: 'gray.800' },
          mythic: { bg: 'orange.500', color: 'white' },
        };
        return rarityColors[props.rarity] || rarityColors.common;
      },
      mana: (props: any) => ({
        bg: colors.mtg[props.color as keyof typeof colors.mtg] || colors.mtg.colorless,
        color: props.color === 'white' ? 'gray.800' : 'white',
        fontWeight: 'bold',
      }),
    },
  },
};

// Global styles
const styles = {
  global: {
    body: {
      bg: 'gray.900',
      color: 'gray.100',
    },
    '*::placeholder': {
      color: 'gray.500',
    },
  },
};

// Font configuration
const fonts = {
  heading: '"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif',
  body: '"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif',
  mono: '"Fira Code", "Courier New", monospace',
};

// Extend the theme
const theme = extendTheme({
  config,
  colors,
  components,
  styles,
  fonts,
  shadows: {
    outline: '0 0 0 3px rgba(14, 104, 171, 0.6)',
  },
  radii: {
    sm: '0.25rem',
    md: '0.5rem',
    lg: '0.75rem',
    xl: '1rem',
    '2xl': '1.5rem',
  },
});

export default theme;

