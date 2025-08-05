import {lazy} from 'react'
import {BrowserRouter, Navigate, Route, Routes} from 'react-router-dom'
import MainLayout from './components/layout/MainLayout'
import ProfilePage from "./features/profile/ProfilePage.tsx";
import {Outlet} from "react-router";
import {useAuth} from "./context/AuthContext.tsx";
import TrainLoader from "./components/ui/TrainLoader.tsx";
import VerificationSuccessPage from "./features/verification/VerificationSuccessPage.tsx";
import PasswordResetPage from "./features/passwordReset/PasswordResetPage.tsx";
import {DefinitionsContextProvider} from "./context/DefinitionsContext.tsx";
import DefinitionDetailsPage from "./features/definitions/DefinitionDetailsPage.tsx";
import LoginLayout from "./components/layout/LoginLayout.tsx";
import {LearningContextProvider} from "./context/LearningContext.tsx";
import ModulePage from "./features/learning/ModulePage.tsx";
import RequireAdmin from "./features/admin/RequireAdmin.tsx";
import ProPage from "./features/admin/ProPage.tsx";
import {AdminActionsProvider} from "./context/AdminActions.tsx";
import LearningValidation from "./features/admin/LearningValidation.tsx";
import LearningManagement from "./features/admin/LearningManagement.tsx";
import ModuleManagement from "./features/admin/ModuleManagement.tsx";
//import RequireAuth from './features/auth/RequireAuth'

// lazy-loaded feature pages
const LoginPage = lazy(() => import('./features/auth/AuthPage'))
const HomePage = lazy(() => import('./features/home/HomePage'))
const LearningPage = lazy(() => import('./features/learning/LearningPage'))
const DefinitionsPage = lazy(() => import('./features/definitions/DefinitionsPage'))
const AdminUsers = lazy(() => import('./features/admin/AdminUsers.tsx'))
// …etc.

export default function AppRouter() {
    function RequireAuth() {
        const {user, loading} = useAuth();

        if (loading) {
            // a) Still checking cookie → show a spinner or nothing
            return <TrainLoader/>;
        }
        if (!user) {
            // b) Not authenticated → redirect to log in
            return <Navigate to="/login" replace/>;
        }
        // c) Authenticated → render child routes
        return <Outlet/>;
    }

    return (
        <BrowserRouter>
            <Routes>
                {/* public */}
                <Route element={<LoginLayout/>}>
                    <Route path="/login" element={<LoginPage/>}/>
                    <Route path="/register" element={<LoginPage/>}/>
                    <Route path="/verify-email" element={<VerificationSuccessPage/>}/>
                    <Route path="/reset-password" element={<PasswordResetPage/>}/>
                    {/* more public routes */}
                </Route>
                {/* protected routes */}
                <Route element={<RequireAuth/>}>
                    <Route element={<MainLayout/>}>
                        {/* Home */}
                        <Route path="/" element={<HomePage/>}/>
                        {/* Dashboard */}
                        <Route index element={<HomePage/>}/>

                        {/* Profile */}
                        <Route path="profile" element={<ProfilePage /* your progress page */ />}/>

                        {/* Definitions/Search */}
                        <Route path="definitions" element={
                            <DefinitionsContextProvider>
                                <Outlet/>
                            </DefinitionsContextProvider>
                        }>
                            <Route index element={<DefinitionsPage/>}/>
                            <Route path=":objectName" element={<DefinitionDetailsPage isNew={false}/>}/>
                            <Route path="new" element={<DefinitionDetailsPage isNew={true}/>}/>
                        </Route>

                        <Route path={"learning"} element={
                            <LearningContextProvider>
                                <Outlet/>
                            </LearningContextProvider>
                        }>
                            <Route path=":moduleId" element={<ModulePage/>}/>
                            <Route index element={<LearningPage/>}/>
                        </Route>

                        {/* Admin */}
                        <Route path="admin" element={<RequireAdmin/>}>
                            <Route path="" element={
                                <AdminActionsProvider>
                                    <Outlet/>
                                </AdminActionsProvider>
                            }>
                                <Route path="metiers" element={<ProPage/>}/>
                                <Route path="users" element={<AdminUsers/>}/>
                                <Route path="learning-validation" element={<LearningValidation/>}/>
                                {/*<Route path="learning" element={<LearningManagement/>}/>*/}
                                <Route path="learning" element={
                                    <LearningContextProvider>
                                        <Outlet/>
                                    </LearningContextProvider>}>
                                    <Route path=":moduleId" element={<ModuleManagement/>}/>
                                    <Route path="create" element={<ModuleManagement isNew={true}/>}/>
                                    <Route index element={<LearningManagement/>}/>
                                </Route>
                                {/* more admin sub-routes */}

                            </Route>
                        </Route>

                    </Route>
                    {/* catch-all */
                    }
                </Route>
                <Route path="*" element={<Navigate to="/" replace/>}/>
            </Routes>
        </BrowserRouter>
    )
}
