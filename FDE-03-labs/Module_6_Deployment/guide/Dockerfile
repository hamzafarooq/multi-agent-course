# The guide is a static site. It is built on the laptop (npm run build), because it reads the lab's files
# from outside this folder; the image only serves the finished pages in dist/.
FROM nginx:1.29-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY dist/ /usr/share/nginx/html/
EXPOSE 8080
