import logo from '../../assets/images/logo-sans-texte.png';
import {useNavigate} from "react-router";

function HeaderLogin() {
    const navigate = useNavigate();
    return (
        <div className="navbar bg-primary shadow-sm flex justify-between items-center px-4 py-1">
            <div className="flex justify-content items-center gap-4 mx-auto">
                <img src={logo} alt="Logo CSEE" className="h-8 w-8 object-contain cursor-pointer"
                     onClick={() => navigate("/")}/>
                <p className="font-bold text-2xl text-white mb-1 cursor-pointer"
                   onClick={() => navigate("/")}>KIP</p>
            </div>
        </div>
    )
}

export default HeaderLogin;