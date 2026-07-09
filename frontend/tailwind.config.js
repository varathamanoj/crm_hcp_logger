/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      colors: {
        // Clinical / pharma-grade palette - deliberately not the generic
        // cream+terracotta or near-black+neon defaults.
        canvas: "#F4F7F8",
        surface: "#FFFFFF",
        ink: "#12222B",
        muted: "#5C7078",
        line: "#DCE4E6",
        brand: {
          50: "#EAF4F4",
          100: "#CFE6E6",
          400: "#2E8E8C",
          500: "#1B6E6E",
          600: "#125555",
          700: "#0B4141",
        },
        sentiment: {
          positive: "#1E8E5A",
          positiveBg: "#E5F5EC",
          neutral: "#B8860B",
          neutralBg: "#FBF3DF",
          negative: "#C23B3B",
          negativeBg: "#FBEAEA",
        },
      },
      keyframes: {
        fieldSync: {
          "0%": { backgroundColor: "rgba(27,110,110,0.16)" },
          "100%": { backgroundColor: "rgba(27,110,110,0)" },
        },
      },
      animation: {
        fieldSync: "fieldSync 1.6s ease-out",
      },
    },
  },
  plugins: [],
};
