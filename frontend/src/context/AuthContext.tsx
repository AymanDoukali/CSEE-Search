import {createContext, type ReactNode, useContext, useEffect, useState} from "react";
import type {AuthContextType, LoginCredentials, SignUpCredentials, User} from "../types/auth.tsx";
import api from '../services/apiClient.tsx';

// 1. Create the context with a “possibly undefined” default.
//    We’ll enforce that consumers are always wrapped in <AuthProvider>.
const AuthContext = createContext<AuthContextType | undefined>(undefined);

// 2. AuthProvider
export function AuthProvider({children}: { children: ReactNode }) {
    // 3. Hold the user in local state. Starts as null (logged out).
    const [user, setUser] = useState<User | null>(null);

    const [loading, setLoading] = useState<boolean>(true);

    useEffect(() => {
        const fetchUser = async () => {
            try {
                const res = await api.get<User>('/auth/me'); // expects user JSON if cookie valid
                console.log(res);
                setUser(res.data);
            } catch {
                setUser(null); // if 401, keep user = null
            } finally {
                setLoading(false);
            }
        };
        fetchUser();
    }, []);

    // 4. login(): calls your /auth/login endpoint, stores token & user
    async function login(creds: LoginCredentials) {
        const res = await api.post<User>('/auth/login', creds);
        if (res.statusText === 'OK') {
            // If login is successful, set the user state
            setUser(res.data);
            return res.data;
        }
        return null;
    }

    // 5. logout(): clear user & auth header
    async function logout() {
        await api.post('/auth/logout');
        setUser(null);
    }

    // 6. Determine if the user is logged in
    const loggedIn = user !== null;

    const signUp = async (signUpData: SignUpCredentials) => {
        return await api.post<{ user: User }>('/users', signUpData);
    }

    const requestPasswordReset = async (email: User['email']) => {
        const res = await api.post('/users/request-password-reset', {email});
        if (res.statusText === 'OK') {
            return res;
        }
        return null;
    }

    const resetPassword = async (token: string, password: string) => {
        console.log({token, new_password: password});
        const res = await api.post('/users/reset-password', {token, new_password: password});
        if (res.statusText === 'OK') {
            return res;
        }
        return null;
    }

    const verifyEmail = async (token: string) => {
        const res = await api.post('/users/verify-email', {token});
        if (res.statusText === 'OK') {
            return res.data;
        }
        return null;
    }
//    Expose `user`, `login`, and `logout` to consumers.
    return (
        <AuthContext.Provider value={{user, login, logout, loggedIn, signUp, loading, requestPasswordReset, verifyEmail, resetPassword,}}>
            {children}
        </AuthContext.Provider>
    )

}
//    Custom hook to consume the AuthContext safely.
//    Throws if used outside <AuthProvider>.
export function useAuth(): AuthContextType {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
}