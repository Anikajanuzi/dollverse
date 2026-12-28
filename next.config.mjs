/** @type {import('next').NextConfig} */
export default { reactStrictMode: false, agentRules: false, devIndicators: false, ...(process.env.STATIC_EXPORT ? { output: "export", assetPrefix: "./", images: { unoptimized: true } } : {}) };
