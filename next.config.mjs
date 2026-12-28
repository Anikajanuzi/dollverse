/** @type {import('next').NextConfig} */
export default { reactStrictMode: false, agentRules: false, ...(process.env.STATIC_EXPORT ? { output: "export", assetPrefix: "./", images: { unoptimized: true } } : {}) };
