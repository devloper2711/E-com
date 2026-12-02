/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // TechBazaar Official Brand Colors derived from Logo
        brand: {
          primary: '#FFBE00',
          hover: '#E5A800',
          yellow: '#FFBE00',
          yellowLight: '#FFFBEB',
          yellowHover: '#E5A800',
          gold: '#FECE02',
          black: '#0B0B0C',
          dark: '#111827',
          surface: '#1E293B',
          gray: '#374151',
          border: '#E5E7EB',
          bg: '#F8FAFC',
        },
        primary: {
          50: '#fffbeb',
          100: '#fef3c7',
          200: '#fde68a',
          300: '#fcd34d',
          400: '#fbbf24',
          500: '#FFBE00', // TechBazaar Primary Logo Yellow
          600: '#E5A800', // Hover / Darker Gold
          700: '#B48200',
          800: '#855F00',
          900: '#5C4100',
        },
        dark: {
          900: '#0B0B0C', // TechBazaar Jet Black
          800: '#111827',
          700: '#1F2937',
          600: '#374151',
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
