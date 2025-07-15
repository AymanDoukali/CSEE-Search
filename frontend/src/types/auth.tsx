// Shape of the user object returned from your backend
import type {AxiosResponse} from "axios";

export interface User {
    id: number
    first: string
    last: string
    email: string
    role: 'utilisateur' | 'contributeur' | 'admin'
    metier?: string | null
}

// Credentials that your login form collects
export interface LoginCredentials {
    email: string
    password: string
}

export interface SignUpCredentials {
    first: string
    last: string
    email: string
    password: string
}

// The context value you’ll provide & consume
export interface AuthContextType {
    user: User | null
    loggedIn: boolean
    login: (creds: LoginCredentials) => Promise<void>
    logout: () => void
    signUp: (signUpData: SignUpCredentials) => Promise<AxiosResponse<{ user: User; }>>
    loading: boolean
}
