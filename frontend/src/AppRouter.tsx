import {lazy} from 'react'
import {BrowserRouter, Navigate, Route, Routes} from 'react-router-dom'
import MainLayout from './components/layout/MainLayout'
import ProfilePage from "./features/profile/ProfilePage.tsx";
//import RequireAuth from './features/auth/RequireAuth'

// lazy-loaded feature pages
const LoginPage = lazy(() => import('./features/auth/AuthPage'))
const HomePage = lazy(() => import('./features/home/HomePage'))
const LearningPage = lazy(() => import('./features/learning/LearningPage'))
const DefinitionsPage = lazy(() => import('./features/definitions/DefinitionsPage'))
const AdminUsers = lazy(() => import('./features/admin/AdminPage'))
// …etc.

export default function AppRouter() {
    return (
        <BrowserRouter>
            <Routes>
                {/* public */}
                <Route path="/login" element={<LoginPage/>}/>

                {/* protected routes */}
                {/*<Route element={<RequireAuth><MainLayout/></RequireAuth>}>*/}
                <Route element={<MainLayout/>}>
                    {/* Home */}
                    <Route path="/" element={<HomePage/>}/>
                    {/* Dashboard */}
                    <Route index element={<LoginPage/>}/>

                    {/* Learning */}
                    <Route path="learning">
                        <Route index element={<LearningPage/>}/>
                        {/*<Route path=":moduleId" element={<ModuleDetail />} />*/}
                    </Route>

                    {/* Profile */}
                    <Route path="profile" element={<ProfilePage /* your progress page */ />}/>

                    {/* Definitions/Search */}
                    <Route path="definitions" element={<DefinitionsPage/>}/>
                    {/*<Route index element={<HomePage/>}/>*/}
                    {/*<Route path=":keyword" element={<DefDetail/>}/>*/}

                    {/* Admin */}
                    <Route path="admin">
                        <Route path="users" element={<AdminUsers/>}/>
                        {/* more admin sub-routes */}
                    </Route>

                </Route>
                {/* catch-all */}
                <Route path="*" element={<Navigate to="/" replace/>}/>
            </Routes>
        </BrowserRouter>
    )
}
