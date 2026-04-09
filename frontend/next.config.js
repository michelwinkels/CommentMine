/** @type {import('next').NextConfig} */
const nextConfig = {
  // In development with the Python backend running, uncomment rewrites:
  // async rewrites() {
  //   return [
  //     { source: "/api/:path*", destination: "http://localhost:8000/api/:path*" },
  //   ];
  // },
};

module.exports = nextConfig;
