# Étape 1 : Build du frontend React avec Vite
FROM node:18-alpine AS build

WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# Étape 2 : Serveur Nginx pour le frontend
FROM nginx:alpine

# Copie les fichiers de build vers Nginx
COPY --from=build /app/dist /usr/share/nginx/html

# 🟢 Corrige ici : on copie le fichier depuis le dossier racine du projet
COPY ../nginx/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
