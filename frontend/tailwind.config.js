/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#4CAF50', // Зеленый
        accent: '#FFC107', // Желтый
        purple: '#9C27B0', // Фиолетовый (ручной ввод)
        orange: '#FF9800', // Оранжевый (из БД)
        pink: '#E91E63', // Розовый (авто расчет)
      },
    },
  },
  plugins: [],
}

