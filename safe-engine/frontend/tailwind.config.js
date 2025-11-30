/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // SAFE brand colors
        safe: {
          purple: '#6366f1',
          blue: '#3b82f6',
          green: '#10b981',
          red: '#ef4444',
          amber: '#f59e0b',
        },
        // Silo colors
        silo: {
          q1: '#8b5cf6', // Research - Purple
          q2: '#3b82f6', // Public Discourse - Blue
          q3: '#ec4899', // Lived Experience - Pink
          q4: '#ef4444', // Perpetrator Tactics - Red
          q5: '#f59e0b', // System Enablement - Amber
          q6: '#10b981', // Prevention - Green
        },
        // Maturity levels
        maturity: {
          emerging: '#9ca3af',
          provisional: '#f59e0b',
          validated: '#3b82f6',
          settled: '#10b981',
        }
      }
    },
  },
  plugins: [],
}
