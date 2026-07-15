/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        cream: "#F7F5EF",
        ink: "#1A1A18",
        sage: {
          DEFAULT: "#6B7A5E",
          light: "#8A9B7D",
          dark: "#4F5D45",
        },
        muted: "#8A8778",
        glass: "rgba(255, 255, 255, 0.55)",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      backdropBlur: {
        xs: "2px",
      },
      boxShadow: {
        glass: "0 8px 32px rgba(26, 26, 24, 0.08)",
        "glass-hover": "0 12px 40px rgba(26, 26, 24, 0.12)",
      },
      borderRadius: {
        xl2: "1.25rem",
      },
    },
  },
  keyframes: {
        drift1: {
          "0%, 100%": { transform: "translate(0, 0)" },
          "50%": { transform: "translate(60px, 40px)" },
        },
        drift2: {
          "0%, 100%": { transform: "translate(0, 0)" },
          "50%": { transform: "translate(-50px, -30px)" },
        },
      },
  plugins: [],
};