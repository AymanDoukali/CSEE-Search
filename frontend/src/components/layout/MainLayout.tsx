import {Outlet} from "react-router";
import Footer from "../ui/Footer.tsx";
import HeaderMain from "../ui/HeaderMain.tsx";

function MainLayout() {
    return (
        <div className="main-layout min-h-screen flex flex-col">
            <HeaderMain/>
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

export default MainLayout;