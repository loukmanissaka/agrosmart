# Étape 1 : Build de l'application
FROM node:18-alpine AS build
WORKDIR /app
# Copier package.json et installer les dépendances
COPY package*.json ./
RUN npm install
# Copier le reste du code et builder
COPY . .
RUN npm run build

# Étape 2 : Serveur Nginx pour servir les fichiers statiques
FROM nginx:alpine
# Copier les fichiers de build vers le répertoire Nginx
COPY --from=build /app/dist /usr/share/nginx/html
# Copier la configuration Nginx personnalisée
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]