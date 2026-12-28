/** @type {import('next').NextConfig} */
export default { reactStrictMode: false, ...(process.env.STATIC_EXPORT ? { output: "export", assetPrefix: "./", images: { unoptimized: true } } : {}) };
