/** @type {import('next').NextConfig} */
const nextConfig = {
  async rewrites() {
    // When NEXT_PUBLIC_USE_BACKEND=true, proxy API calls to Python backend
    if (process.env.NEXT_PUBLIC_USE_BACKEND === "true") {
      return [
        { source: "/api/:path*", destination: "http://localhost:8000/api/:path*" },
      ];
    }
    return [];
  },
};

module.exports = nextConfig;
