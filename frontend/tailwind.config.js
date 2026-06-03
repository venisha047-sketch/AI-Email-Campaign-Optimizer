module.exports = {
  content: ["./src/**/*.{js,jsx,ts,tsx}", "./public/index.html"],
  theme: {
    extend: {
      colors: {
        brand: {
          primary: "#6366F1",
          primaryDark: "#4F46E5",
          secondary: "#8B5CF6",
          success: "#10B981",
          warning: "#F59E0B",
          danger: "#EF4444",
          info: "#3B82F6",
          bg: "#F9FAFB",
          border: "#E5E7EB",
          text: "#111827",
          muted: "#6B7280"
        }
      },
      boxShadow: {
        soft: "0 18px 40px rgba(99, 102, 241, 0.08)"
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"]
      }
    }
  },
  plugins: []
};

