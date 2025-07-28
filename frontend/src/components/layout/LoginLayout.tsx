import "../../styles/index.css"
import HeaderLogin from "../ui/HeaderLogin.tsx";
import {Outlet} from "react-router";
import Footer from "../ui/Footer.tsx";

function LoginLayout() {
    return (
        <div className="main-layout min-h-screen flex flex-col">
            <HeaderLogin/>
            <nav className="main-nav">
                {/* Navigation links would go here */}
            </nav>
            <main className="main-content">
                {/* Main content will be rendered here */}
                <Outlet/>
            </main>
            <Footer/>
        </div>
    );
}

export default LoginLayout;