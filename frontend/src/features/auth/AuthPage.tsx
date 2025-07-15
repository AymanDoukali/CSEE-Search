import "../../styles/index.css";
import LoginForm from "../../components/ui/LoginForm.tsx";
import {type Location, type NavigateFunction, useLocation, useNavigate} from "react-router";
import RegisterForm from "../../components/ui/RegisterForm.tsx";
import {useEffect} from "react";
import {useAuth} from "../../context/AuthContext.tsx";

function AuthPage() {
    const location:Location = useLocation();
    const endpoint:string|undefined = location.pathname.split("/").pop();
    const {user, loading} = useAuth();
    const navigate:NavigateFunction = useNavigate();
    useEffect(() => {
        if (user) {
            navigate("/");
        }
    }, [user, navigate]);

    if (loading) {
        return <div>Loading…</div>;
    }

    let form;
    if (endpoint === "login") {
        form = <LoginForm />;
    } else if (endpoint === "register") {
        form = <RegisterForm />;
    } else {
        form = <div>Invalid endpoint</div>;
    }

    return (
        <div className="flex flex-col items-center justify-center min-h-screen bg-base-100">
            {form}
        </div>
    );
}

export default AuthPage;