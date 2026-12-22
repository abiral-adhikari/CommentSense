/** @type {import('next').NextConfig} */
module.exports = {
  images: {
    domains: [
      "lh3.googleusercontent.com",
      "avatars.githubusercontent.com",
      "i.pinimg.com",
      "images.pexels.com",
    ],
  },
  async rewrites() {
    const api = process.env.FLASK_URL || "http://127.0.0.1:5328";
    return [{ source: "/api/flask/:path*", destination: api + "/:path*" }];
  },
};
