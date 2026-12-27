/**
 * API配置文件
 */

// 优先读取 Vite 环境变量（.env 中的 VITE_API_BASE_URL），未配置时回退到本地开发地址。
// Docker / Nginx 同源部署时把它设为空字符串，请求会走相对路径 /api/...
const configuredBaseURL = import.meta.env.VITE_API_BASE_URL
const baseURL = (configuredBaseURL === undefined ? 'http://127.0.0.1:8000' : configuredBaseURL).replace(/\/+$/, '')

// API基础URL配置
export const apiConfig = {
  // 后端API基础URL
  baseURL,
}
