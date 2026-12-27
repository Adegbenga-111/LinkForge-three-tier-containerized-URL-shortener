FROM node:22-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

ARG VITE_API_URL
ARG VITE_REDIRECT_URL
ARG VITE_ANALYTICS_URL

ENV VITE_API_URL=$VITE_API_URL
ENV VITE_REDIRECT_URL=$VITE_REDIRECT_URL
ENV VITE_ANALYTICS_URL=$VITE_ANALYTICS_URL

RUN npm run build

FROM nginx:alpine

COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
