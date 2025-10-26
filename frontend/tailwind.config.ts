import type { Config } from 'tailwindcss'

export default {
  darkMode: ['class'],
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#4169E1',
          foreground: '#ffffff',
        },
        success: {
          DEFAULT: '#10B981',
          foreground: '#ffffff',
        },
      },
      boxShadow: {
        soft: '0 10px 25px -10px rgba(0,0,0,0.15)'
      },
      borderRadius: {
        '2xl': '1rem'
      },
    },
  },
  plugins: [],
} satisfies Config
