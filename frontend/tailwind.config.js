/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#0f1117",
        panel: "#171a23",
        line: "#2a2f3d",
        accent: "#7c3aed"
      }
    }
  },
  plugins: []
};
