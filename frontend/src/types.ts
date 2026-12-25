export interface User { id: string; username: string; email: string; display_name: string; created_at: string }
export interface TokenPair { access_token: string; refresh_token: string; token_type: string }
export interface Course { id: string; title: string; description: string; created_at: string }
export interface CourseSave { title: string; description: string }
export interface Document { id: string; course_id: string | null; filename: string; file_size: number; status: string; created_at: string }
export interface Note { id: string; title: string; content: string; course_id: string | null; created_at: string; updated_at: string }
export interface NoteSave { title: string; content: string; course_id: string | null }
export interface RegisterIn { username: string; email: string; password: string; confirm_password: string }