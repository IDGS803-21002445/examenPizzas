module.exports = {
  content: [
    "./templates/**/*.html",
    "./static/**/*.js",
    "./node_modules/flowbite/**/*.js"
  ],
  theme: {
    extend: {},
  },
  plugins: [
    require('flowbite/plugin')
  ],
}
// Este archivo es necesario porque en Tailwind CSS v4 el comando `init` ya no existe.
// La configuración se debe crear manualmente, especialmente cuando se utilizan
// plugins como Flowbite, que requieren ser registrados aquí.