FROM node:22-alpine

WORKDIR /app
COPY package.json ./
RUN npm install

COPY . .

ENV PROXY_TARGET=http://backend:8000
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host"]
