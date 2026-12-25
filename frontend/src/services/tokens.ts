import type { TokenPair } from '../types'
const ACCESS = 'study_business_access'
const REFRESH = 'study_business_refresh'
export const accessToken = () => localStorage.getItem(ACCESS) || ''
export const refreshToken = () => localStorage.getItem(REFRESH) || ''
export function saveTokens(pair: TokenPair) { localStorage.setItem(ACCESS, pair.access_token); localStorage.setItem(REFRESH, pair.refresh_token) }
export function clearTokens() { localStorage.removeItem(ACCESS); localStorage.removeItem(REFRESH) }