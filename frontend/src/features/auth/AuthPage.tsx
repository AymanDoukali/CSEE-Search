import "../../styles/index.css";
import LoginForm from "../../components/ui/LoginForm.tsx";

function AuthPage() {
    return (
        <div className="flex flex-col items-center justify-center min-h-screen bg-base-100">
            <LoginForm/>
        </div>
    )
}

export default AuthPage;