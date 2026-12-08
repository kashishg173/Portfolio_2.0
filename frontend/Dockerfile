FROM node:22-slim

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

EXPOSE 5173

# --host is required so the dev server accepts connections from outside the
# container (Vite binds to localhost only by default, which Docker's port
# mapping can't reach). This runs Vite's dev server with hot-reload, for
# local development convenience only — production deploys to Firebase
# Hosting from `npm run build`'s static output, not this container.
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
