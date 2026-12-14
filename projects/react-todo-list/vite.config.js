import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'

// https://vitejs.dev/config/
export default defineConfig({
  base: '/Web-Development/projects/react-todo-list/',
  plugins: [react()],
})
