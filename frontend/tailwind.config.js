/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // A股红涨绿跌
        'stock-up': '#ef4444',
        'stock-down': '#22c55e',
        'stock-flat': '#6b7280',
      },
    },
  },
  plugins: [],
  // 禁用Tailwind的预设样式，避免与Ant Design冲突
  corePlugins: {
    preflight: false,
  },
}
