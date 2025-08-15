/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // MTG Color Identity
        'mtg-white': '#FFFBD5',
        'mtg-blue': '#0E68AB',
        'mtg-black': '#150B00',
        'mtg-red': '#D3202A',
        'mtg-green': '#00733E',
        'mtg-colorless': '#CAC5C0',
        'mtg-multicolor': '#F8D664',
      },
      fontFamily: {
        'mtg': ['Beleren', 'serif'],
      },
      animation: {
        'card-hover': 'card-hover 0.3s ease-in-out',
        'mana-pulse': 'mana-pulse 2s ease-in-out infinite',
      },
      keyframes: {
        'card-hover': {
          '0%': { transform: 'translateY(0px) scale(1)' },
          '100%': { transform: 'translateY(-4px) scale(1.02)' },
        },
        'mana-pulse': {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.7' },
        },
      },
    },
  },
  plugins: [
    require('daisyui'),
    require('@tailwindcss/typography'),
  ],
  daisyui: {
    themes: [
      {
        mtg: {
          "primary": "#D3202A",
          "primary-content": "#ffffff",
          "secondary": "#0E68AB", 
          "secondary-content": "#ffffff",
          "accent": "#00733E",
          "accent-content": "#ffffff",
          "neutral": "#150B00",
          "neutral-content": "#ffffff",
          "base-100": "#1f2937",
          "base-200": "#374151",
          "base-300": "#4b5563",
          "base-content": "#f9fafb",
          "info": "#0EA5E9",
          "success": "#22C55E",
          "warning": "#F59E0B",
          "error": "#EF4444",
        },
      },
      "dark",
      "light",
    ],
    darkTheme: "mtg",
    base: true,
    styled: true,
    utils: true,
    prefix: "",
    logs: true,
    themeRoot: ":root",
  },
}
