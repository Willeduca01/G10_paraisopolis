/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: '#0F1E36',
          light: '#1A2F52',
          dark: '#0A1526',
        },
      },
    },
  },
  plugins: [],
};
