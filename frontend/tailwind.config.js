/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        'violet-neon': '#8b5cf6',
        'gold': '#fbbf24',
      },
    },
  },
  plugins: [],
}
