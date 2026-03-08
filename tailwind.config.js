/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './app/**/*.{js,ts,jsx,tsx}',
    './components/**/*.{js,ts,jsx,tsx}',
    './pages/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        dark: {
          50: '#e4e4ef',
          100: '#c8c8dd',
          200: '#a8a8c0',
          300: '#8888a0',
          400: '#6a6a85',
          500: '#4a4a60',
          600: '#2a2a3a',
          700: '#1a1a24',
          800: '#0e0e12',
        },
        accent: {
          50: '#f2f0fe',
          500: '#7b6ff0',
          600: '#6b5ee0',
          700: '#5a4dd0',
        },
      },
      fontSize: {
        xs: ['0.75rem', { lineHeight: '1rem' }],
        sm: ['0.875rem', { lineHeight: '1.25rem' }],
        base: ['1rem', { lineHeight: '1.5rem' }],
        lg: ['1.125rem', { lineHeight: '1.75rem' }],
        xl: ['1.25rem', { lineHeight: '1.75rem' }],
      },
      boxShadow: {
        glow: '0 0 20px rgba(123, 111, 240, 0.25)',
      },
    },
  },
  plugins: [],
}
